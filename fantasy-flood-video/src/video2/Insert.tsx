import React from 'react';
import {AbsoluteFill, OffthreadVideo, Sequence, getStaticFiles, staticFile} from 'remotion';
import type {InsertId} from './script';

// Вставки: пока ведущий говорит, поверх студии идёт короткий монтаж (кадры из фильма
// «Война серверов» — их нарезает scripts/v2-inserts.sh в public/video2/inserts/).
// Если файла вставки нет, ролик просто остаётся в студии.

const FILES = new Set(getStaticFiles().map((f) => f.name));
export const insertFile = (id: InsertId): string | null => {
	const name = `video2/inserts/${id}.mp4`;
	return FILES.has(name) ? name : null;
};

const cl = (x: number) => Math.min(1, Math.max(0, x));

// from — кадр композиции, с которого началась вставка; age — секунд с её начала; len — сколько она длится
export const Insert: React.FC<{file: string; from: number; age: number; len: number; height: number; speed?: number}> = ({file, from, age, len, height, speed = 1}) => {
	const zoom = 1.03 + 0.05 * cl(age / Math.max(1, len));
	const flash = 0.4 * (1 - cl(age / 0.14));
	return (
		<AbsoluteFill style={{top: (1080 - height) / 2, height, overflow: 'hidden', backgroundColor: '#000'}}>
			<Sequence from={from} layout="none">
				<OffthreadVideo
					src={staticFile(file)}
					muted
					playbackRate={speed}
					style={{position: 'absolute', left: 0, top: (height - 1080) / 2, width: 1920, height: 1080, transform: `scale(${zoom})`, filter: 'contrast(1.07) saturate(1.1)'}}
				/>
			</Sequence>
			{/* виньетка и короткая вспышка на склейке — чтобы вставка была в одном стиле со студией */}
			<AbsoluteFill style={{background: 'radial-gradient(ellipse at center, rgba(0,0,0,0) 55%, rgba(0,0,0,0.5) 100%)'}} />
			{flash > 0.01 ? <AbsoluteFill style={{backgroundColor: '#fff', opacity: flash}} /> : null}
		</AbsoluteFill>
	);
};
