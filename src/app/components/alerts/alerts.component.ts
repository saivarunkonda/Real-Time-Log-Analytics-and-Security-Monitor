import { Component, OnInit } from '@angular/core';
import { CommonModule } from '@angular/common';
import { MatCardModule } from '@angular/material/card';
import { MatIconModule } from '@angular/material/icon';
import { MatTableModule } from '@angular/material/table';
import { MatButtonModule } from '@angular/material/button';
import { MatTooltipModule } from '@angular/material/tooltip';
import { LogAnalyticsService } from '../../services/log-analytics.service';
import { SecurityThreat } from '../../models/log.model';

@Component({
  selector: 'app-alerts',
  standalone: true,
  imports: [
    CommonModule,
    MatCardModule,
    MatIconModule,
    MatTableModule,
    MatButtonModule,
    MatTooltipModule
  ],
  templateUrl: './alerts.component.html',
  styleUrls: ['./alerts.component.scss']
})
export class AlertsComponent implements OnInit {
  recentAlerts: SecurityThreat[] = [];
  displayedColumns: string[] = ['timestamp', 'severity', 'threatType', 'ipAddress', 'action'];

  constructor(private logAnalyticsService: LogAnalyticsService) {}

  ngOnInit(): void {
    this.loadAlerts();
    this.subscribeToNewAlerts();
  }

  private loadAlerts(): void {
    this.logAnalyticsService.getThreats('HIGH').subscribe({
      next: (threats) => {
        this.recentAlerts = threats.slice(0, 10);
      },
      error: (err) => console.error('Error loading alerts:', err)
    });
  }

  private subscribeToNewAlerts(): void {
    this.logAnalyticsService.threat$.subscribe({
      next: (threat) => {
        if (threat.severity === 'HIGH' || threat.severity === 'CRITICAL') {
          this.recentAlerts.unshift(threat);
          if (this.recentAlerts.length > 10) {
            this.recentAlerts.pop();
          }
        }
      }
    });
  }

  getSeverityClass(severity: string): string {
    switch (severity) {
      case 'CRITICAL':
        return 'severity-critical';
      case 'HIGH':
        return 'severity-high';
      case 'MEDIUM':
        return 'severity-medium';
      default:
        return 'severity-low';
    }
  }

  dismissAlert(index: number): void {
    this.recentAlerts.splice(index, 1);
  }
}
