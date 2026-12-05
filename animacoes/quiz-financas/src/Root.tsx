import {Composition} from 'remotion';
import {Quiz} from './Quiz';
export const Root = () => (
  <Composition id="Quiz" component={Quiz} durationInFrames={1500} fps={30} width={1080} height={1920} />
);
