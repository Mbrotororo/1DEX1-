import React from 'react';
import {Composition} from 'remotion';
import {FloodVideo} from './FloodVideo';
import {DANCE_DURATION_S, DANCE_FPS, DANCE_HEIGHT, DANCE_WIDTH} from './dance/config';
import {DanceVideo} from './dance/DanceVideo';
import {DURATION_S, FPS, HEIGHT, WIDTH} from './lib/timeline';

export const RemotionRoot: React.FC = () => {
	return (
		<>
			<Composition
				id="FloodVideo"
				component={FloodVideo}
				durationInFrames={DURATION_S * FPS}
				fps={FPS}
				width={WIDTH}
				height={HEIGHT}
			/>
			<Composition
				id="DanceVideo"
				component={DanceVideo}
				durationInFrames={DANCE_DURATION_S * DANCE_FPS}
				fps={DANCE_FPS}
				width={DANCE_WIDTH}
				height={DANCE_HEIGHT}
			/>
		</>
	);
};
