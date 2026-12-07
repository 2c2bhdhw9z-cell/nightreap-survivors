/**
 * The depth kit: the handful of numbers that make a flat sprite read as an object standing on a floor.
 *
 * ONE LIGHT, ALWAYS UP AND TO THE LEFT
 * Every raised surface in the game is lit on its top and left edges and shadowed on its bottom and right.
 * That single rule is what ties the HUD, the menus and the field together — if three different screens
 * invent three different light directions, the game looks like three games. React Native panels and GL
 * panels read these same numbers through `constants/theme`-adjacent tables, so the bevel on a menu button
 * and the bevel on an item socket are the same bevel.
 *
 * THIS IS NOT 3D
 * There is no camera tilt, no perspective, no depth buffer. Depth here is three cheap lies that the eye
 * accepts instantly: a contact shadow under a body, the body drawn a few pixels above its own shadow, and
 * a lit rim on every raised edge. All of it is draw-side only — nothing in this file is read by the
 * simulation, so none of it can desync a co-op run or change a replay.
 */

/** The numbers. World pixels unless a name says otherwise. */
export const DEPTH = {
  /** How dark a contact shadow is drawn, out of 255, before the stage tint multiplies it. */
  shadowAlpha: 112,
  /** Contact shadows are squashed vertically. A shadow as tall as the body reads as a second body. */
  shadowSquash: 0.45,
  /** Width of a body's shadow compared with the body itself. */
  shadowWidth: 0.92,
  /** Pixels between the feet and the bottom of the shadow cell. */
  shadowDrop: 1,
  /**
   * How many horizontal strips the walking band is sorted into.
   *
   * Sixteen is chosen against a 240-pixel-tall view on the shortest side: about fifteen world pixels per
   * strip, which at the drawing scale is under a pixel of visible seam. More strips costs a longer scan
   * over the enemy pool for no visible gain.
   */
  bands: 16,
  /** Pixels of lit rim on a raised GL panel, and of shadow under it. */
  bevel: 2,
  /** How far a pressed menu button sinks, in layout points. */
  pressDepth: 2,
} as const;

/**
 * How far each character's body is drawn above its own feet, in world pixels.
 *
 * Four is deliberately small. The eye only needs the body detached from its shadow by a pixel or two to
 * read height; anything larger starts to look like the character is hovering, and a hovering survivor in
 * a crowd of grounded monsters is worse than no depth at all.
 */
export const PLAYER_HEIGHT = 4;

/**
 * How far an enemy's body is drawn above its feet, from the size it is drawn at.
 *
 * Bigger bodies stand taller, because that is the relationship the eye already knows. A grave warden and
 * a wightling drawn at the same height would read as the same thing twice.
 */
export function enemyHeight(radius: number, boss: boolean): number {
  const scaled = Math.round((radius || 0) * 0.5);
  const base = scaled < 2 ? 2 : scaled > 6 ? 6 : scaled;
  return boss ? base + 4 : base;
}
