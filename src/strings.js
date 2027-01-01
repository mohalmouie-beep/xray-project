// All interface text lives here so Arabic can be added later.
export const t = {
  title: 'Anatomy viewer', regions: { head: 'Head', hand_left: 'Left hand', hand_right: 'Right hand' },
  systems: { skin: 'Skin', skeleton: 'Skeleton', muscles: 'Muscles', vessels: 'Vessels', brain: 'Brain', eyes: 'Eyes and orbit' },
  search: 'Find a structure', solo: 'Solo', show: 'Show', hide: 'Hide', all: 'Show everything again', loading: 'Loading models…',
  looks: { solid: 'Solid', xray: 'See-through' }, 
  presets: { natural: 'Natural', soft: 'Soft', hologram: 'Hologram', classic: 'Classic X-ray' },
  controls: {   // name, what it does
    strength: ['Strength', 'How dense the tissue looks, overall'], clear: ['Transparency', 'How much of the real picture behind shows through'],
    bright: ['Brightness', 'How much light the anatomy gives off'], contrast: ['Contrast', 'Difference between thin and thick areas'],
    edge: ['Edge light', 'Light along the outlines: the hologram feel'], sharp: ['Edge sharpness', 'Low: wide and soft. High: thin and crisp'],
    glow: ['Glow', 'Soft halo of light around everything'], spread: ['Glow size', 'How far the halo spreads (needs Glow above 0)'], tint: ['X-ray blue', 'From natural colours to blue-white'] },
  tuning: 'Look controls', layers: 'Layers', reset: 'Reset', copy: 'Copy settings', copied: 'Copied', background: 'Background', backgrounds: { dark: 'Dark', light: 'Light', camera: 'Camera' },
  cameraError: 'The camera did not start. Allow it in the browser, close other apps that use it, then press Camera again.',
  opacity: 'Opacity', none: 'No structure with that name',
};
