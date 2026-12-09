import { CandlestickSeries, createChart, type IChartApi, type UTCTimestamp } from 'lightweight-charts'
import { useEffect, useRef } from 'react'
import type { Bar } from './api'

export function Chart({ bars }: { bars: Bar[] }) {
  const container = useRef<HTMLDivElement>(null)
  const chart = useRef<IChartApi | null>(null)

  useEffect(() => {
    if (!container.current) return
    const c = createChart(container.current, {
      autoSize: true,
      layout: { background: { color: '#0f1115' }, textColor: '#c9ced6' },
      grid: { vertLines: { color: '#1c2028' }, horzLines: { color: '#1c2028' } },
      timeScale: { timeVisible: true, secondsVisible: false },
    })
    chart.current = c
    return () => {
      c.remove()
      chart.current = null
    }
  }, [])

  useEffect(() => {
    const c = chart.current
    if (!c) return
    const series = c.addSeries(CandlestickSeries)
    series.setData(bars.map((b) => ({ ...b, time: b.time as UTCTimestamp })))
    c.timeScale().fitContent()
    return () => c.removeSeries(series)
  }, [bars])

  return <div ref={container} className="chart" data-testid="chart" />
}
