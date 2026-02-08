import { Injectable } from '@angular/core';
import { Observable, from, of } from 'rxjs';
import { map, catchError, switchMap } from 'rxjs/operators';

@Injectable({
  providedIn: 'root'
})
export class AppSyncService {
  private client: any = null;
  private apolloLoaded = false;

  constructor() {
    this.initializeApolloClient().catch(err => 
      console.warn('AppSync initialization warning:', err)
    );
  }

  /**
   * Initialize Apollo Client for AWS AppSync
   * Falls back to mock implementation if Apollo Client is not available
   */
  private async initializeApolloClient(): Promise<void> {
    try {
      // Dynamic import to avoid hard dependency
      // @ts-ignore - Apollo Client is optional, error is caught below
      const { ApolloClient, InMemoryCache, HttpLink } = await import('@apollo/client');
      
      const httpLink = new HttpLink({
        uri: 'https://your-appsync-endpoint.appsync-api.us-east-1.amazonaws.com/graphql',
        credentials: 'include'
      });

      this.client = new ApolloClient({
        link: httpLink,
        cache: new InMemoryCache()
      });
      
      this.apolloLoaded = true;
      console.log('✓ Apollo Client initialized successfully');
    } catch (error) {
      this.apolloLoaded = false;
      console.warn('⚠ Apollo Client not available. Using mock mode.');
      console.warn('To enable live AppSync features: npm install @apollo/client graphql');
    }
  }

  /**
   * Subscribe to real-time threats
   */
  subscribeToThreats(): Observable<any> {
    if (!this.apolloLoaded || !this.client) {
      return this.getMockThreatUpdates();
    }

    try {
      // Dynamically import gql if available
      return from(import('@apollo/client')).pipe(
        switchMap(({ gql }) => {
          const subscription = gql`
            subscription OnThreatDetected {
              onThreatDetected {
                id
                threatType
                severity
                ipAddress
                detectedAt
                description
                country
                latitude
                longitude
              }
            }
          `;

          return from(
            this.client.subscribe({
              query: subscription
            }).toPromise()
          ).pipe(
            map((result: any) => result.data.onThreatDetected),
            catchError(err => {
              console.error('Subscription error:', err);
              return this.getMockThreatUpdates();
            })
          );
        }),
        catchError(err => {
          console.warn('Could not load gql from @apollo/client');
          return this.getMockThreatUpdates();
        })
      );
    } catch (error) {
      return this.getMockThreatUpdates();
    }
  }

  /**
   * Query dashboard metrics
   */
  queryMetrics(): Observable<any> {
    if (!this.apolloLoaded || !this.client) {
      return this.getMockMetrics();
    }

    try {
      return from(import('@apollo/client')).pipe(
        switchMap(({ gql }) => {
          const query = gql`
            query GetMetrics {
              getDashboardMetrics {
                totalThreatsToday
                criticalAlerts
                blockedIPs
                trafficByCountry {
                  country
                  count
                }
                trafficTrend {
                  timestamp
                  totalRequests
                  successCount
                  errorCount
                  averageResponseTime
                  threatsDetected
                }
              }
            }
          `;

          return from(
            this.client.query({
              query: query
            }).toPromise()
          ).pipe(
            map((result: any) => result.data.getDashboardMetrics),
            catchError(err => {
              console.error('Query error:', err);
              return this.getMockMetrics();
            })
          );
        }),
        catchError(err => this.getMockMetrics())
      );
    } catch (error) {
      return this.getMockMetrics();
    }
  }

  /**
   * Query threats with filter
   */
  queryThreats(severity?: string): Observable<any> {
    if (!this.apolloLoaded || !this.client) {
      return this.getMockThreats(severity);
    }

    try {
      return from(import('@apollo/client')).pipe(
        switchMap(({ gql }) => {
          const query = gql`
            query GetThreats($severity: String) {
              getThreats(severity: $severity) {
                id
                threatType
                severity
                ipAddress
                detectedAt
                description
                country
                latitude
                longitude
                failedAttempts
                isBlacklisted
              }
            }
          `;

          return from(
            this.client.query({
              query: query,
              variables: { severity }
            }).toPromise()
          ).pipe(
            map((result: any) => result.data.getThreats),
            catchError(err => {
              console.error('Query error:', err);
              return this.getMockThreats(severity);
            })
          );
        }),
        catchError(err => this.getMockThreats(severity))
      );
    } catch (error) {
      return this.getMockThreats(severity);
    }
  }

  /**
   * Mutation to block IP
   */
  blockIpAddress(ipAddress: string): Observable<any> {
    if (!this.apolloLoaded || !this.client) {
      return this.getMockBlockResult(ipAddress);
    }

    try {
      return from(import('@apollo/client')).pipe(
        switchMap(({ gql }) => {
          const mutation = gql`
            mutation BlockIP($ipAddress: String!) {
              blockIPAddress(ipAddress: $ipAddress) {
                success
                message
                ipAddress
              }
            }
          `;

          return from(
            this.client.mutate({
              mutation: mutation,
              variables: { ipAddress }
            }).toPromise()
          ).pipe(
            map((result: any) => result.data.blockIPAddress),
            catchError(err => {
              console.error('Mutation error:', err);
              return this.getMockBlockResult(ipAddress);
            })
          );
        }),
        catchError(err => this.getMockBlockResult(ipAddress))
      );
    } catch (error) {
      return this.getMockBlockResult(ipAddress);
    }
  }

  // Mock implementations for development/fallback
  private getMockThreatUpdates(): Observable<any> {
    return of({
      id: 'mock-threat-' + Date.now(),
      threatType: 'MOCK_THREAT',
      severity: 'MEDIUM',
      ipAddress: '192.168.1.100',
      detectedAt: new Date().toISOString(),
      description: 'Mock threat (AppSync not connected)',
      country: 'US',
      latitude: 0,
      longitude: 0
    });
  }

  private getMockMetrics(): Observable<any> {
    return of({
      totalThreatsToday: 5,
      criticalAlerts: 1,
      blockedIPs: ['192.168.1.100', '10.0.0.5'],
      trafficByCountry: [
        { country: 'US', count: 150 },
        { country: 'UK', count: 75 },
        { country: 'DE', count: 45 }
      ],
      trafficTrend: [
        {
          timestamp: new Date().toISOString(),
          totalRequests: 1000,
          successCount: 950,
          errorCount: 50,
          averageResponseTime: 145,
          threatsDetected: 1
        }
      ]
    });
  }

  private getMockThreats(severity?: string): Observable<any> {
    const allThreats = [
      {
        id: 'threat-1',
        threatType: 'BRUTE_FORCE',
        severity: 'HIGH',
        ipAddress: '192.168.1.100',
        detectedAt: new Date().toISOString(),
        description: 'Mock brute force attempt',
        country: 'US',
        failedAttempts: 5,
        isBlacklisted: false
      },
      {
        id: 'threat-2',
        threatType: 'SQL_INJECTION',
        severity: 'CRITICAL',
        ipAddress: '10.0.0.5',
        detectedAt: new Date().toISOString(),
        description: 'Mock SQL injection attempt',
        country: 'RU',
        failedAttempts: 0,
        isBlacklisted: true
      }
    ];

    if (severity) {
      return of(allThreats.filter(t => t.severity === severity));
    }
    return of(allThreats);
  }

  private getMockBlockResult(ipAddress: string): Observable<any> {
    return of({
      success: true,
      message: `IP ${ipAddress} blocked successfully (mock)`,
      ipAddress: ipAddress,
      addedAt: new Date().toISOString()
    });
  }
}
