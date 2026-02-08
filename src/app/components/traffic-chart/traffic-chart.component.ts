import { Component, OnInit } from '@angular/core';
import { CommonModule } from '@angular/common';
import { MatCardModule } from '@angular/material/card';
import { MatIconModule } from '@angular/material/icon';
import { MatProgressSpinnerModule } from '@angular/material/progress-spinner';
import { NgChartsModule } from 'ng2-charts';
import { LogAnalyticsService } from '../../services/log-analytics.service';

@Component({
  selector: 'app-traffic-chart',
  standalone: true,
  imports: [
    CommonModule,
    MatCardModule,
    MatIconModule,
    MatProgressSpinnerModule,
    NgChartsModule
  ],
  templateUrl: './traffic-chart.component.html',
  styleUrls: ['./traffic-chart.component.scss']
})
export class TrafficChartComponent implements OnInit {
  chartData: any;
  chartOptions: any;
  isLoading = true;

  constructor(private logAnalyticsService: LogAnalyticsService) {}

  ngOnInit(): void {
    this.loadTrafficData();
  }

  private loadTrafficData(): void {
    this.logAnalyticsService.getTrafficTrend(24).subscribe({
      next: (data) => {
        this.chartData = {
          labels: data.map(d => new Date(d.timestamp).toLocaleTimeString()),
          datasets: [
            {
              label: 'Total Requests',
              data: data.map(d => d.totalRequests),
              borderColor: '#2196f3',
              backgroundColor: 'rgba(33, 150, 243, 0.1)',
              tension: 0.4
            },
            {
              label: 'Threats',
              data: data.map(d => d.threatsDetected),
              borderColor: '#ff6b6b',
              backgroundColor: 'rgba(255, 107, 107, 0.1)',
              tension: 0.4,
              yAxisID: 'y1'
            }
          ]
        };

        this.chartOptions = {
          responsive: true,
          interaction: {
            mode: 'index',
            intersect: false,
          },
          plugins: {
            legend: {
              labels: {
                color: '#fff'
              }
            }
          },
          scales: {
            y: {
              type: 'linear',
              display: true,
              position: 'left',
              ticks: {
                color: 'rgba(255, 255, 255, 0.6)'
              },
              grid: {
                color: 'rgba(255, 255, 255, 0.1)'
              }
            },
            y1: {
              type: 'linear',
              display: true,
              position: 'right',
              ticks: {
                color: 'rgba(255, 107, 107, 0.6)'
              },
              grid: {
                drawOnChartArea: false
              }
            },
            x: {
              ticks: {
                color: 'rgba(255, 255, 255, 0.6)'
              },
              grid: {
                color: 'rgba(255, 255, 255, 0.1)'
              }
            }
          }
        };

        this.isLoading = false;
      },
      error: (err) => {
        console.error('Error loading traffic data:', err);
        this.isLoading = false;
      }
    });
  }
}
