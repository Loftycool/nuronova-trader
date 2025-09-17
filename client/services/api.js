import { API_BASE_URL } from './config';

async function _json(res) {
  if (!res.ok) {
    const text = await res.text();
    throw new Error(`HTTP ${res.status}: ${text}`);
  }
  return res.json();
}

export async function getIntraday(capital = 10000) {
  const r = await fetch(`${API_BASE_URL}/suggestions/intraday?capital=${capital}`);
  return _json(r);
}

export async function getSwing(capital = 10000) {
  const r = await fetch(`${API_BASE_URL}/suggestions/swing?capital=${capital}`);
  return _json(r);
}
