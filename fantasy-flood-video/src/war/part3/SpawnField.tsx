import React from 'react';
import * as THREE from 'three';
import {SPAWN_FOG, SpawnWorld} from '../../dance/Spawn';

// Третья часть идёт на спавне HolyWorld — том самом, где был последний танец:
// площадь с деревянной тропой, лиса на постаменте, надпись HOLY WORLD в небе,
// пруд, домики, фонари. Свет — ровный дневной, как в том ролике.
// Площадь — вокруг (0, 0, 0), лиса — на севере (−z), тропа идёт вдоль z.

export const SpawnField: React.FC<{t: number; logo: THREE.Texture}> = ({t, logo}) => (
	<>
		<hemisphereLight args={['#ffffff', '#b9c6d3', 1.05 * Math.PI]} />
		<directionalLight position={[-4, 9, 7]} color="#ffffff" intensity={1.25 * Math.PI} />
		<fogExp2 attach="fog" args={[SPAWN_FOG, 0.0105]} />
		<SpawnWorld t={t} logo={logo} />
	</>
);
