export interface Log {
  id: string;
  timestamp: Date;
  ipAddress: string;
  requestType: 'GET' | 'POST' | 'PUT' | 'DELETE' | 'PATCH';
  endpoint: string;
  statusCode: number;
  responseTime: number;
  userAgent: string;
  country?: string;
  latitude?: number;
  longitude?: number;
}

export interface SecurityThreat {
  id: string;
  threatType: 'BRUTE_FORCE' | 'SQL_INJECTION' | 'DDoS' | 'SUSPICIOUS_IP';
  severity: 'LOW' | 'MEDIUM' | 'HIGH' | 'CRITICAL';
  ipAddress: string;
  detectedAt: Date;
  description: string;
  country?: string;
  latitude?: number;
  longitude?: number;
  failedAttempts?: number;
  isBlacklisted?: boolean;
}

export interface TrafficSummary {
  timestamp: Date;
  totalRequests: number;
  successCount: number;
  errorCount: number;
  averageResponseTime: number;
  threatsDetected: number;
}

export interface DashboardMetrics {
  totalThreatsToday: number;
  criticalAlerts: number;
  blockedIPs: string[];
  trafficByCountry: { country: string; count: number }[];
  trafficTrend: TrafficSummary[];
}
