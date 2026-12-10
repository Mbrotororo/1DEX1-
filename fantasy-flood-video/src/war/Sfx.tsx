import React from 'react';
import {Audio, Sequence, staticFile} from 'remotion';

// Звуки Minecraft по событиям сцены: файл из public/sounds (npm run war:sounds),
// момент в секундах, громкость и высота (как pitch у звуков в игре).
export type SfxEvent = {t: number; s: string; v?: number; pitch?: number};

export const Sfx: React.FC<{events: SfxEvent[]; fps: number}> = ({events, fps}) => (
	<>
		{events.map((e, i) => (
			<Sequence key={i} from={Math.max(0, Math.round(e.t * fps))} layout="none">
				<Audio src={staticFile(`sounds/${e.s}.ogg`)} volume={e.v ?? 1} playbackRate={e.pitch ?? 1} />
			</Sequence>
		))}
	</>
);
