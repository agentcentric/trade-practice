import { afterEach, describe, expect, it, vi } from 'vitest'
import { barsUrl, fetchBars } from './api'

describe('api', () => {
  afterEach(() => vi.restoreAllMocks())

  it('builds the bars URL', () => {
    expect(barsUrl('ES', '5m')).toBe('/api/bars?symbol=ES&interval=5m')
  })

  it('returns bars from the response', async () => {
    const bars = [{ time: 1, open: 1, high: 2, low: 0.5, close: 1.5, volume: 10 }]
    vi.stubGlobal('fetch', vi.fn().mockResolvedValue({ ok: true, json: async () => ({ bars }) }))
    await expect(fetchBars('NQ', '1h')).resolves.toEqual(bars)
  })

  it('throws on an error response', async () => {
    vi.stubGlobal('fetch', vi.fn().mockResolvedValue({ ok: false, status: 502 }))
    await expect(fetchBars('ES', '5m')).rejects.toThrow('502')
  })
})
