import { useEffect, useState } from 'react'
import { type Bar, fetchBars, type Interval, type Symbol } from './api'
import { Chart } from './Chart'

export default function App() {
  const [symbol, setSymbol] = useState<Symbol>('ES')
  const [interval, setBarInterval] = useState<Interval>('5m')
  const [bars, setBars] = useState<Bar[]>([])
  const [error, setError] = useState<string | null>(null)

  useEffect(() => {
    let cancelled = false
    fetchBars(symbol, interval)
      .then((b) => {
        if (cancelled) return
        setBars(b)
        setError(null)
      })
      .catch((e: Error) => !cancelled && setError(e.message))
    return () => {
      cancelled = true
    }
  }, [symbol, interval])

  return (
    <main>
      <header>
        <h1>trade-practice</h1>
        <select aria-label="Symbol" value={symbol} onChange={(e) => setSymbol(e.target.value as Symbol)}>
          <option value="ES">ES (E-mini S&amp;P 500)</option>
          <option value="NQ">NQ (E-mini Nasdaq-100)</option>
        </select>
        <select aria-label="Interval" value={interval} onChange={(e) => setBarInterval(e.target.value as Interval)}>
          <option value="5m">5 minutes</option>
          <option value="1h">1 hour</option>
        </select>
        {error && <span role="alert">{error}</span>}
      </header>
      <Chart bars={bars} />
    </main>
  )
}
