import type { EChartsOption } from 'echarts';
import type { Algorithm } from '@/types/algorithm';

export interface ChartData {
  name: string;
  code: string;
  option: EChartsOption;
}

export function createChartOption(
  item: { name: string; code: string },
  algorithm: Algorithm,
  data: number[],
  existingSeries?: any[]
): ChartData {
  return {
    name: item.name,
    code: item.code,
    option: {
      title: {
        text: item.name
      },
      tooltip: {
        trigger: 'axis'
      },
      legend: {
        data: existingSeries ? [...existingSeries.map((s) => s.name), algorithm.name] : [algorithm.name]
      },
      xAxis: {
        type: 'category',
        data: Array.from({ length: data.length }, (_, i) => i + 1)
      },
      yAxis: {
        type: 'value'
      },
      series: existingSeries
        ? [
            ...existingSeries,
            {
              name: algorithm.name,
              type: 'line',
              data: data,
              showAllSymbol: true
            }
          ]
        : [
            {
              name: algorithm.name,
              type: 'line',
              data: data,
              showAllSymbol: true
            }
          ]
    }
  };
}
