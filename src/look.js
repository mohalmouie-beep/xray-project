// Every adjustable value of the see-through look, in one place. Ranges, defaults, presets, saving. Names and hints are in strings.js.
export const CONTROLS = { strength: [0.1, 4, 1], clear: [0, 1, 0], bright: [0.3, 3, 1], contrast: [0.4, 2.5, 1], edge: [0, 4, 1], sharp: [0.8, 6, 2.5], glow: [0, 2, 0], spread: [0.05, 1, 0.35], tint: [0, 1, 0] };   // min, max, default
export const PRESETS = {
  natural: {},
  soft: { strength: 0.7, contrast: 0.8, edge: 0.6, sharp: 1.6, glow: 0.5, spread: 0.7 },
  hologram: { strength: 0.4, clear: 0.25, bright: 1.1, edge: 2, sharp: 3.2, glow: 0.6, spread: 0.4, tint: 0.4 },
  classic: { strength: 0.6, bright: 0.85, contrast: 1.3, edge: 0.3, tint: 1 },
};
const KEY = 'anatomy-mirror-look', fresh = () => Object.fromEntries(Object.entries(CONTROLS).map(([k, c]) => [k, c[2]]));
export const look = Object.fromEntries(Object.entries(fresh()).map(([k, value]) => [k, { value }]));   // shared shader uniforms
export const settings = () => Object.fromEntries(Object.entries(look).map(([k, u]) => [k, u.value]));
export function use(values, save = true) {
  for (const [k, v] of Object.entries({ ...fresh(), ...values })) if (k in look && Number.isFinite(+v)) look[k].value = Math.min(CONTROLS[k][1], Math.max(CONTROLS[k][0], +v));
  if (save) try { localStorage.setItem(KEY, JSON.stringify(settings())); } catch { /* private window: settings just aren't remembered */ }
}
export function restore() { try { use(JSON.parse(localStorage.getItem(KEY)) || {}, false); } catch { use({}, false); } }
