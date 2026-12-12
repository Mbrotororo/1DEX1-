import React from 'react';
import {Composition, Still} from 'remotion';
import {FloodVideo} from './FloodVideo';
import {DANCE_DURATION_S, DANCE_FPS, DANCE_HEIGHT, DANCE_WIDTH} from './dance/config';
import {DanceVideo} from './dance/DanceVideo';
import {DROP_DUR} from './war/DropScene';
import {TEST_DUR} from './war/TestScene';
import {WAR_FPS, WAR_H, WAR_W, WarDrop, WarField, WarLineup, WarTest} from './war/WarFilm';
import {MOVIE_FRAMES, WarMovie} from './war/film/Movie';
import {P2_FRAMES, Part2Movie} from './war/part2/Part2Movie';
import {ARMY_PREVIEW_FRAMES, WarArmy3} from './war/part3/ArmyPreview';
import {LIVE_FPS, LIVE_FRAMES, LIVE_H, LIVE_W, WarLive3} from './war/part3/LiveTest';
import {ALIVE_FPS, ALIVE_FRAMES, ALIVE_H, ALIVE_W, AliveTest} from './war/alive/AliveTest';
import {MOVES_FRAMES, WarMoves3} from './war/part3/MovesTest';
import {P3_FRAMES, Part3Movie} from './war/part3/film/Part3Movie';
import {THUMB_H, THUMB_W, WarThumb} from './war/thumb/Thumb';
import {INTRO_FRAMES, IntroMovie} from './war/intro/IntroMovie';
import {DURATION_S, FPS, HEIGHT, WIDTH} from './lib/timeline';

export const RemotionRoot: React.FC = () => {
	return (
		<>
			<Composition id="FloodVideo" component={FloodVideo} durationInFrames={DURATION_S * FPS} fps={FPS} width={WIDTH} height={HEIGHT} />
			<Composition id="DanceVideo" component={DanceVideo} durationInFrames={DANCE_DURATION_S * DANCE_FPS} fps={DANCE_FPS} width={DANCE_WIDTH} height={DANCE_HEIGHT} />
			<Composition id="WarTest" component={WarTest} durationInFrames={TEST_DUR} fps={WAR_FPS} width={WAR_W} height={WAR_H} />
			<Composition id="WarDrop" component={WarDrop} durationInFrames={DROP_DUR} fps={WAR_FPS} width={WAR_W} height={WAR_H} />
			<Composition id="WarMovie" component={WarMovie} durationInFrames={MOVIE_FRAMES} fps={WAR_FPS} width={WAR_W} height={WAR_H} />
			<Composition id="WarIntro" component={IntroMovie} durationInFrames={INTRO_FRAMES} fps={WAR_FPS} width={WAR_W} height={WAR_H} />
			<Composition id="WarPart2" component={Part2Movie} durationInFrames={P2_FRAMES} fps={WAR_FPS} width={WAR_W} height={WAR_H} />
			<Composition id="WarField" component={WarField} durationInFrames={30} fps={WAR_FPS} width={WAR_W} height={WAR_H} />
			<Composition id="WarArmy3" component={WarArmy3} durationInFrames={ARMY_PREVIEW_FRAMES} fps={WAR_FPS} width={WAR_W} height={WAR_H} />
			<Composition id="WarLive3" component={WarLive3} durationInFrames={LIVE_FRAMES} fps={LIVE_FPS} width={LIVE_W} height={LIVE_H} />
			<Composition id="AliveTest" component={AliveTest} durationInFrames={ALIVE_FRAMES} fps={ALIVE_FPS} width={ALIVE_W} height={ALIVE_H} />
			<Composition id="WarPart3" component={Part3Movie} durationInFrames={P3_FRAMES} fps={WAR_FPS} width={WAR_W} height={WAR_H} />
			<Composition id="WarMoves3" component={WarMoves3} durationInFrames={MOVES_FRAMES} fps={LIVE_FPS} width={LIVE_W} height={LIVE_H} />
			<Still id="WarThumb" component={WarThumb} width={THUMB_W} height={THUMB_H} />
			<Composition id="WarLineup" component={WarLineup} durationInFrames={20} fps={WAR_FPS} width={WAR_W} height={WAR_H} />
		</>
	);
};
