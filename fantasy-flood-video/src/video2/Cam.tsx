import {useThree} from '@react-three/fiber';
import React, {useLayoutEffect} from 'react';
import * as THREE from 'three';

// Камера кадра: где стоит, куда смотрит, угол объектива, наклон горизонта
export type Shot = {pos: THREE.Vector3; look: THREE.Vector3; fov: number; roll?: number};

export const Cam: React.FC<{shot: Shot}> = ({shot}) => {
	const camera = useThree((s) => s.camera) as THREE.PerspectiveCamera;
	useLayoutEffect(() => {
		camera.position.copy(shot.pos);
		const r = shot.roll ?? 0;
		camera.up.set(Math.sin(r), Math.cos(r), 0);
		camera.lookAt(shot.look);
		camera.fov = shot.fov;
		camera.near = 0.05;
		camera.far = 60;
		camera.updateProjectionMatrix();
		camera.updateMatrixWorld();
	});
	return null;
};
