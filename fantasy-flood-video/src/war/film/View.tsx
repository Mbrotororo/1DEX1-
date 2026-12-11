import {useThree} from '@react-three/fiber';
import React, {useLayoutEffect} from 'react';
import * as THREE from 'three';
import type {WarAssets} from '../assets';
import {Battlefield, FieldLights} from '../Battlefield';
import {cameraAt} from '../camera';
import {Chute} from '../Chute';
import {Fighter, FreeItem} from '../Fighter';
import {FlashLights, Sparks} from '../Sparks';
import {droppedAt, droppedId, hurtAt, leftAt, matsAt, placeAt, poseAt, rightAt} from '../stage';
import {Wind} from '../Wind';
import {Flyers, LOGO_TL, Lightning, pcAt} from './fx';
import type {SceneDef} from './scene';

const NO_HEAD = new THREE.Matrix4().makeScale(0, 0, 0);

// Кадр сцены: мир, бойцы, парашюты, выпавшее оружие, вихри, искры, эффекты
// сцены и камера по планам. Мир один на весь фильм — меняются только актёры.
// T — время от начала фильма: по нему идут сквозные вещи (экран ПК, разбитый логотип)
export const SceneView: React.FC<{def: SceneDef; ft: number; T: number; assets: WarAssets}> = ({def, ft, T, assets}) => {
	const t = def.clock.S(ft);
	const camera = useThree((s) => s.camera) as THREE.PerspectiveCamera;
	const c = cameraAt(def.shots, def.shakes, ft, t);
	useLayoutEffect(() => {
		camera.position.copy(c.pos);
		if (c.up) camera.up.copy(c.up);
		else camera.up.set(0, 1, 0);
		camera.lookAt(c.look);
		if (c.roll) camera.rotateZ(c.roll);
		camera.fov = c.fov;
		camera.updateProjectionMatrix();
	});
	const pc = pcAt(T);
	const fix = Math.min(1, Math.max(0, (T - LOGO_TL.fix0) / (LOGO_TL.fix1 - LOGO_TL.fix0)));
	const mood = {pcTake: pc.take, pcEvap: pc.evap, logoBrk: T - LOGO_TL.brk, logoFix: fix, ...def.mood(t, ft)};
	const Fx = def.fx;
	return (
		<>
			<FieldLights mood={mood} />
			<Battlefield t={t} assets={assets} mood={mood} cam={c.pos} />
			{def.actors.map((a, i) => {
				const hidden = def.hide?.(a.def.id, t, a);
				const m0 = matsAt(a, t);
				const eyes = def.headless?.(a, t);
				const mats = eyes === 'arm' ? {...m0, head: NO_HEAD, body: NO_HEAD, legR: NO_HEAD, legL: NO_HEAD, armL: NO_HEAD} : eyes ? {...m0, head: NO_HEAD} : m0;
				const drop = droppedAt(a, t);
				const dropId = droppedId(a);
				return (
					<React.Fragment key={`${a.def.id}-${i}`}>
						{hidden ? null : (
							<Fighter
								def={a.def}
								assets={assets}
								mats={mats}
								look={{hurt: hurtAt(a, t), glow: 0.7, alpha: 1, time: t}}
								dropped={Boolean(drop) || (a.drop !== undefined && t >= a.drop.t && (a.drop.until === undefined || t < a.drop.until))}
								right={rightAt(a, t) ?? null}
								left={leftAt(a, t) ?? null}
							/>
						)}
						{drop && dropId ? <FreeItem m={drop} id={dropId} assets={assets} /> : null}
						{!hidden && a.chute && t >= a.chute.t0 - 0.05 && t < a.chute.t1 + 2 ? (
							<Chute span={a.chute} t={t} mats={mats} facing={placeAt(a, t).facing + poseAt(a, t).yaw} logo={assets.ftLogo} />
						) : null}
					</React.Fragment>
				);
			})}
			<Wind gusts={def.gusts} charges={def.charges} t={t} assets={assets} />
			<Sparks bursts={def.bursts} t={t} snowTex={assets.snowTex} />
			<FlashLights bursts={def.bursts} t={t} />
			{def.flights.length ? <Flyers flights={def.flights} t={t} assets={assets} /> : null}
			{def.bolts.length ? <Lightning bolts={def.bolts} t={t} /> : null}
			{Fx ? <Fx t={t} ft={ft} assets={assets} cam={camera} /> : null}
		</>
	);
};
