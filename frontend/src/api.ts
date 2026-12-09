export type Bar = {
  time: number // UTC seconds since epoch
  open: number
  high: number
  low: number
  close: number
  volume: number
}

export type Symbol = 'ES' | 'NQ'
export type Interval = '5m' | '1h'

const API_URL = import.meta.env.VITE_API_URL ?? ''

export function barsUrl(symbol: Symbol, interval: Interval): string {
  const params = new URLSearchParams({ symbol, interval })
  return `${API_URL}/api/bars?${params.toString()}`
}

export async function fetchBars(symbol: Symbol, interval: Interval): Promise<Bar[]> {
  const res = await fetch(barsUrl(symbol, interval))
  if (!res.ok) throw new Error(`Failed to load bars: ${res.status}`)
  const body = (await res.json()) as { bars: Bar[] }
  return body.bars
}
