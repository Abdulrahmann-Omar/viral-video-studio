import { Composition, getInputProps } from "remotion";
import { Film } from "./Film";
import TL from "./timeline.json";

// Drafts render at 30 fps and half scale (see package.json "draft"); the final render uses the timeline's fps.
const FPS = Number((getInputProps() as { fps?: number }).fps ?? TL.fps);

export const Root = () => (
  <>
    <Composition id="Film-16x9" component={Film} defaultProps={{ mode: "h" as const }} fps={FPS}
      durationInFrames={Math.round(TL.duration * FPS)} width={1920} height={1080} />
    <Composition id="Film-9x16" component={Film} defaultProps={{ mode: "v" as const }} fps={FPS}
      durationInFrames={Math.round(TL.duration * FPS)} width={1080} height={1920} />
  </>
);
