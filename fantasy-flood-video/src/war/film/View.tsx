import {useFrame, useThree} from '@react-three/fiber';
import React, {useLayoutEffect, useMemo, useRef} from 'react';
import * as THREE from 'three';
import type {WarAssets} from '../assets';
import {Battlefield, FieldLights} from '../Battlefield';
import {cameraAt, type CamState} from '../camera';
import {Horse} from '../intro/HorseModel';
import {Town} from '../intro/TownView';
import {Chute} from '../Chute';
import {Fighter, FreeItem} from '../Fighter';
import {FlashLights, Sparks} from '../Sparks';
import {droppedAt, droppedId, hurtAt, leftAt, matsAt, placeAt, poseAt, rightAt} from '../stage';
import {Wind} from '../Wind';
import {bloodLevel} from '../blood';
import {eyesAt} from '../face';
import {Gore, withoutSevered} from '../Gore';
import {SpawnField} from '../part3/SpawnField';
import {Spawn3Field} from '../part3/Spawn3';
import {Frost} from '../part3/Frost';
import {isOff} from '../sever';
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
	const TT = def.frozenT ?? T;
	const pc = pcAt(TT);
	const fix = Math.min(1, Math.max(0, (TT - LOGO_TL.fix0) / (LOGO_TL.fix1 - LOGO_TL.fix0)));
	const mood = {pcTake: pc.take, pcEvap: pc.evap, logoBrk: TT - LOGO_TL.brk, logoFix: fix, ...def.mood(t, ft)};
	const Fx = def.fx;
	const split = def.split?.map((v) => ({rect: v.rect, cam: cameraAt(v.shots, [], ft, t)}));
	return (
		<>
			{def.world === 'town' ? (
				<Town t={t} assets={assets} state={def.town?.(t, ft) ?? {}} cam={c.pos} />
			) : def.world === 'spawn' ? (
				<SpawnField t={t} logo={assets.logo} />
			) : def.world === 'spawn3' ? (
				<Spawn3Field t={t} atlas={assets.atlas} state={def.spawn3?.(t, ft)} assets={assets} cam={c.pos} />
			) : (
				<>
					<FieldLights mood={mood} />
					<Battlefield t={t} assets={assets} mood={mood} cam={c.pos} />
				</>
			)}
			{def.mounts
				?.filter((m) => t >= (m.show ?? -1e9))
				.map((m) => (
					<Horse key={m.id} m={m} t={t} tex={assets.horses[m.coat]} />
				))}
			{split ? <SplitRender views={split} /> : null}
			{def.actors.map((a, i) => {
				const hidden = def.hide?.(a.def.id, t, a);
				const m0 = a.sever ? withoutSevered(a, t, matsAt(a, t)) : matsAt(a, t);
				const eyes = def.headless?.(a, t);
				const mats = eyes === 'arm' ? {...m0, head: NO_HEAD, body: NO_HEAD, legR: NO_HEAD, legL: NO_HEAD, armL: NO_HEAD} : eyes ? {...m0, head: NO_HEAD} : m0;
				const drop = droppedAt(a, t);
				const dropId = droppedId(a);
				const look = {hurt: hurtAt(a, t), glow: 0.7, alpha: 1, time: t, blood: bloodLevel(a.blood, t), eyes: a.alive ? eyesAt(a.def.id, t, a.deadAt, a.wakeAt) : 0};
				// отрубленная рука уносит с собой то, что держала
				const right = a.sever && isOff(a, t, 'armR') ? null : (rightAt(a, t) ?? null);
				const left = a.sever && isOff(a, t, 'armL') ? null : (leftAt(a, t) ?? null);
				return (
					<React.Fragment key={`${a.def.id}-${i}`}>
						{hidden ? null : (
							<Fighter
								def={a.def}
								assets={assets}
								mats={mats}
								look={look}
								dropped={Boolean(drop) || (a.drop !== undefined && t >= a.drop.t && (a.drop.until === undefined || t < a.drop.until))}
								right={right}
								left={left}
							/>
						)}
						{!hidden && a.sever ? <Gore a={a} t={t} assets={assets} look={look} /> : null}
						{drop && dropId ? <FreeItem m={drop} id={dropId} assets={assets} /> : null}
						{!hidden && a.chute && t >= a.chute.t0 - 0.05 && t < a.chute.t1 + 2 ? (
							<Chute span={a.chute} t={t} mats={mats} facing={placeAt(a, t).facing + poseAt(a, t).yaw} logo={assets.ftLogo} />
						) : null}
					</React.Fragment>
				);
			})}
			{def.world === 'spawn3' ? <Frost actors={def.actors} len={def.len} t={t} /> : null}
			<Wind gusts={def.gusts} charges={def.charges} t={t} assets={assets} />
			<Sparks bursts={def.bursts} t={t} snowTex={assets.snowTex} />
			<FlashLights bursts={def.bursts} t={t} />
			{def.flights.length ? <Flyers flights={def.flights} t={t} assets={assets} /> : null}
			{def.bolts.length ? <Lightning bolts={def.bolts} t={t} /> : null}
			{Fx ? <Fx t={t} ft={ft} assets={assets} cam={camera} /> : null}
		</>
	);
};

// Экран на части (звонок): та же сцена с разных камер в своих прямоугольниках кадра
const SplitRender: React.FC<{views: {rect: [number, number, number, number]; cam: CamState}[]}> = ({views}) => {
	const ref = useRef(views);
	ref.current = views;
	const cams = useMemo(() => views.map(() => new THREE.PerspectiveCamera(40, 1, 0.1, 900)), [views.length]);
	useFrame(({gl, scene, size}) => {
		gl.autoClear = false;
		gl.setScissorTest(true);
		gl.setViewport(0, 0, size.width, size.height);
		gl.setScissor(0, 0, size.width, size.height);
		gl.setClearColor('#000000', 1);
		gl.clear();
		ref.current.forEach((v, i) => {
			const [x, y, w, h] = v.rect;
			const px = Math.round(x * size.width);
			const py = Math.round((1 - y - h) * size.height);
			const pw = Math.round(w * size.width);
			const ph = Math.round(h * size.height);
			gl.setViewport(px, py, pw, ph);
			gl.setScissor(px, py, pw, ph);
			const c = cams[i];
			c.aspect = pw / ph;
			c.fov = v.cam.fov;
			c.position.copy(v.cam.pos);
			c.up.set(0, 1, 0);
			c.lookAt(v.cam.look);
			if (v.cam.roll) c.rotateZ(v.cam.roll);
			c.updateProjectionMatrix();
			gl.render(scene, c);
		});
		gl.setScissorTest(false);
		gl.setViewport(0, 0, size.width, size.height);
		gl.autoClear = true;
	}, 1);
	return null;
};
