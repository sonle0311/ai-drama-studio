export type CueKind = "line" | "vo" | "system";

export type Cue = {
  /** Output-time seconds, measured from the rendered segments. */
  start: number;
  end: number;
  /** One on-screen line of a Kịch bản.md line in its burned form. */
  text: string;
  /** Dialogue, an inner or narrating voice, or the system's voice -- read from Kịch bản.md. */
  kind: CueKind;
  /** Words to highlight, each occurring in `text`. */
  keys: string[];
};

export type ScreenTextStyle = "caption" | "card" | "system" | "task" | "corner";
export type Rarity = "Huyền thoại" | "Sử thi" | "Hiếm";

export type ScreenText = {
  /** Output-time seconds. */
  start: number;
  end: number;
  style: ScreenTextStyle;
  /** Rows or items, each traced to a [Chữ trên hình] line in Kịch bản.md. */
  items: { text: string; rarity: Rarity | null }[];
  /** Seconds left at `start`, already resolved for 「Nối tiếp」; null when nothing counts down. */
  countdown: number | null;
};

export type OverlayProps = {
  cues: Cue[];
  screenTexts: ScreenText[];
  width: number;
  height: number;
  fps: number;
  durationInSeconds: number;
};

export const defaultProps: OverlayProps = {
  cues: [],
  screenTexts: [],
  width: 1080,
  height: 1920,
  fps: 30,
  durationInSeconds: 1,
};
