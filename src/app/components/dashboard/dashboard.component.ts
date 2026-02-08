import { Component, OnInit, OnDestroy } from '@angular/core';
import { CommonModule } from '@angular/common';
import { Observable, Subject, interval } from 'rxjs';
import { takeUntil, switchMap, tap } from 'rxjs/operators';
import { MatToolbarModule } from '@angular/material/toolbar';
import { MatCardModule } from '@angular/material/card';
import { MatIconModule } from '@angular/material/icon';
import { MatButtonModule } from '@angular/material/button';
import { MatTableModule } from '@angular/material/table';
import { MatProgressSpinnerModule } from '@angular/material/progress-spinner';
import { MatTooltipModule } from '@angular/material/tooltip';
import { LogAnalyticsService } from '../../services/log-analytics.service';
import { AppSyncService } from '../../services/appsync.service';
import { DashboardMetrics, SecurityThreat, TrafficSummary } from '../../models/log.model';

@Component({
  selector: 'app-dashboard',
  standalone: true,
  imports: [
    CommonModule,
    MatToolbarModule,
    MatCardModule,
    MatIconModule,
    MatButtonModule,
    MatTableModule,
    MatProgressSpinnerModule,
    MatTooltipModule
  ],
  templateUrl: './dashboard.component.html',
  styleUrls: ['./dashboard.component.scss']
})
export class DashboardComponent implements OnInit, OnDestroy {
  metrics: DashboardMetrics | null = null;
  threats: SecurityThreat[] = [];
  trafficTrend: TrafficSummary[] = [];
  
  criticalAlerts: SecurityThreat[] = [];
  
  isLoading = true;
  error: string | null = null;

  private destroy$ = new Subject<void>();
  private threatUpdateSubject = new Subject<SecurityThreat>();

  constructor(
    private logAnalyticsService: LogAnalyticsService,
    private appSyncService: AppSyncService
  ) {}

  ngOnInit(): void {
    this.loadDashboardMetrics();
    this.subscribeToRealTimeThreats();
    this.subscribeToMetricsUpdates();
  }

  ngOnDestroy(): void {
    this.destroy$.next();
    this.destroy$.complete();
  }

  /**
   * Load initial dashboard metrics
   */
  private loadDashboardMetrics(): void {
    this.logAnalyticsService.getDashboardMetrics()
      .pipe(
        tap((data) => {
          this.metrics = data;
          this.trafficTrend = data.trafficTrend;
          this.isLoading = false;
        }),
        takeUntil(this.destroy$)
      )
      .subscribe({
        error: (err) => {
          this.error = 'Failed to load dashboard metrics';
          console.error(err);
          this.isLoading = false;
        }
      });
  }

  /**
   * Poll metrics every 5 seconds
   */
  private subscribeToMetricsUpdates(): void {
    interval(5000)
      .pipe(
        switchMap(() => this.logAnalyticsService.getDashboardMetrics()),
        takeUntil(this.destroy$)
      )
      .subscribe({
        next: (data) => {
          this.metrics = data;
          this.trafficTrend = data.trafficTrend;
        },
        error: (err) => console.error('Error fetching metrics:', err)
      });
  }

  /**
   * Subscribe to real-time threats via AppSync WebSocket
   */
  private subscribeToRealTimeThreats(): void {
    this.appSyncService.subscribeToThreats()
      .pipe(takeUntil(this.destroy$))
      .subscribe({
        next: (threat: SecurityThreat) => {
          this.addThreat(threat);
          if (threat.severity === 'CRITICAL' || threat.severity === 'HIGH') {
            this.criticalAlerts.unshift(threat);
            if (this.criticalAlerts.length > 10) {
              this.criticalAlerts.pop();
            }
          }
        },
        error: (err) => console.error('Error subscribing to threats:', err)
      });
  }

  /**
   * Add threat to the list (keeping only recent ones)
   */
  private addThreat(threat: SecurityThreat): void {
    this.threats.unshift(threat);
    if (this.threats.length > 50) {
      this.threats.pop();
    }
  }

  /**
   * Block an IP address
   */
  blockIpAddress(ipAddress: string): void {
    this.appSyncService.blockIpAddress(ipAddress)
      .pipe(takeUntil(this.destroy$))
      .subscribe({
        next: (result) => {
          if (result.success) {
            console.log(`IP ${ipAddress} blocked successfully`);
          }
        },
        error: (err) => console.error('Error blocking IP:', err)
      });
  }

  /**
   * Download security report
   */
  downloadReport(): void {
    this.logAnalyticsService.downloadSecurityReport()
      .pipe(takeUntil(this.destroy$))
      .subscribe({
        next: (blob) => {
          const url = window.URL.createObjectURL(blob);
          const a = document.createElement('a');
          a.href = url;
          a.download = `security-report-${new Date().toISOString().split('T')[0]}.pdf`;
          a.click();
          window.URL.revokeObjectURL(url);
        },
        error: (err) => console.error('Error downloading report:', err)
      });
  }

  /**
   * Get threat count by severity
   */
  getThreatCountBySeverity(severity: string): number {
    return this.threats.filter(t => t.severity === severity).length;
  }

  /**
   * Determine severity badge color
   */
  getSeverityColor(severity: string): string {
    switch (severity) {
      case 'CRITICAL':
        return '#d32f2f';
      case 'HIGH':
        return '#f57c00';
      case 'MEDIUM':
        return '#fbc02d';
      case 'LOW':
        return '#388e3c';
      default:
        return '#9e9e9e';
    }
  }
}
