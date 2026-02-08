import { Injectable } from '@angular/core';
import { HttpClient } from '@angular/common/http';
import { Observable, Subject, interval } from 'rxjs';
import { map, switchMap, startWith } from 'rxjs/operators';
import { Log, SecurityThreat, TrafficSummary, DashboardMetrics } from '../models/log.model';
import { environment } from '../../environments/environment';

@Injectable({
  providedIn: 'root'
})
export class LogAnalyticsService {
  private apiUrl = environment.apiUrl;
  private threatSubject = new Subject<SecurityThreat>();
  public threat$ = this.threatSubject.asObservable();

  constructor(private http: HttpClient) {
    this.initializeWebSocket();
  }

  /**
   * Initialize WebSocket connection for real-time updates (via AppSync)
   */
  private initializeWebSocket(): void {
    // This would connect to AWS AppSync GraphQL endpoint
    // Using WebSocket for real-time subscriptions
    console.log('Initializing WebSocket for AppSync...');
  }

  /**
   * Get dashboard metrics
   */
  getDashboardMetrics(): Observable<DashboardMetrics> {
    return this.http.get<DashboardMetrics>(`${this.apiUrl}/metrics`).pipe(
      map(metrics => ({
        ...metrics,
        trafficTrend: metrics.trafficTrend.map(t => ({
          ...t,
          timestamp: new Date(t.timestamp)
        }))
      }))
    );
  }

  /**
   * Poll metrics at specified interval
   */
  pollMetrics(intervalMs: number = 5000): Observable<DashboardMetrics> {
    return interval(intervalMs).pipe(
      startWith(0),
      switchMap(() => this.getDashboardMetrics())
    );
  }

  /**
   * Get all threats with optional filtering
   */
  getThreats(severity?: string): Observable<SecurityThreat[]> {
    let url = `${this.apiUrl}/threats`;
    if (severity) {
      url += `?severity=${severity}`;
    }
    return this.http.get<SecurityThreat[]>(url).pipe(
      map(threats => threats.map(t => ({
        ...t,
        detectedAt: new Date(t.detectedAt)
      })))
    );
  }

  /**
   * Get threat by ID
   */
  getThreatById(id: string): Observable<SecurityThreat> {
    return this.http.get<SecurityThreat>(`${this.apiUrl}/threats/${id}`);
  }

  /**
   * Get traffic logs
   */
  getLogs(limit: number = 100): Observable<Log[]> {
    return this.http.get<Log[]>(`${this.apiUrl}/logs?limit=${limit}`).pipe(
      map(logs => logs.map(l => ({
        ...l,
        timestamp: new Date(l.timestamp)
      })))
    );
  }

  /**
   * Block an IP address
   */
  blockIp(ipAddress: string): Observable<any> {
    return this.http.post(`${this.apiUrl}/blacklist`, { ipAddress });
  }

  /**
   * Get geographic distribution of traffic
   */
  getTrafficByCountry(): Observable<{ country: string; count: number }[]> {
    return this.http.get<{ country: string; count: number }[]>(`${this.apiUrl}/traffic-by-country`);
  }

  /**
   * Get traffic trend data for charts
   */
  getTrafficTrend(hours: number = 24): Observable<TrafficSummary[]> {
    return this.http.get<TrafficSummary[]>(`${this.apiUrl}/traffic-trend?hours=${hours}`).pipe(
      map(data => data.map(d => ({
        ...d,
        timestamp: new Date(d.timestamp)
      })))
    );
  }

  /**
   * Download security report as PDF
   */
  downloadSecurityReport(): Observable<Blob> {
    return this.http.get(`${this.apiUrl}/report/security-audit`, { responseType: 'blob' });
  }

  /**
   * Emit real-time threat updates (simulated or from WebSocket)
   */
  emitThreat(threat: SecurityThreat): void {
    this.threatSubject.next(threat);
  }
}
