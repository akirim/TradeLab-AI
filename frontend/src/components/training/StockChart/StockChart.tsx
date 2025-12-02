import { Card } from '@/components/common/Card';
import {
  Chart as ChartJS,
  CategoryScale,
  LinearScale,
  PointElement,
  LineElement,
  Title,
  Tooltip,
  Legend,
  Filler,
} from 'chart.js';
import { Line } from 'react-chartjs-2';
import { GraphDataPoint } from '@/api/models';
import { formatDate, formatCurrency } from '@/utils/formatters';

ChartJS.register(
  CategoryScale,
  LinearScale,
  PointElement,
  LineElement,
  Title,
  Tooltip,
  Legend,
  Filler
);

export interface StockChartProps {
  data: GraphDataPoint[];
  symbol?: string;
}

export const StockChart = ({ data, symbol }: StockChartProps) => {
  const chartData = {
    labels: data.map((point) => formatDate(point.date, 'short')),
    datasets: [
      {
        label: symbol ? `${symbol} Kapanış Fiyatı` : 'Kapanış Fiyatı',
        data: data.map((point) => point.close),
        borderColor: 'rgb(59, 130, 246)',
        backgroundColor: 'rgba(59, 130, 246, 0.1)',
        fill: true,
        tension: 0.4,
        pointRadius: 0,
        pointHoverRadius: 5,
      },
    ],
  };

  const options = {
    responsive: true,
    maintainAspectRatio: true,
    aspectRatio: 2,
    plugins: {
      legend: {
        display: true,
        position: 'top' as const,
      },
      tooltip: {
        mode: 'index' as const,
        intersect: false,
        callbacks: {
          label: (context: any) => {
            return `${context.dataset.label}: ${formatCurrency(context.parsed.y)}`;
          },
        },
      },
    },
    scales: {
      x: {
        grid: {
          color: 'rgba(148, 163, 184, 0.1)',
        },
        ticks: {
          maxTicksLimit: 10,
          color: 'rgb(148, 163, 184)',
        },
      },
      y: {
        grid: {
          color: 'rgba(148, 163, 184, 0.1)',
        },
        ticks: {
          color: 'rgb(148, 163, 184)',
          callback: (value: any) => formatCurrency(value, 'USD'),
        },
      },
    },
    interaction: {
      mode: 'nearest' as const,
      axis: 'x' as const,
      intersect: false,
    },
  };

  return (
    <Card
      title="Fiyat Grafiği"
      subtitle={symbol ? `${symbol} kapanış fiyatları` : 'Kapanış fiyatları'}
    >
      <div className="w-full">
        <Line data={chartData} options={options} />
      </div>
    </Card>
  );
};

