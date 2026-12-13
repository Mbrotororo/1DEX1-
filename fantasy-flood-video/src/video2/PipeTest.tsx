import {ThreeCanvas} from '@remotion/three';
import React from 'react';
import {AbsoluteFill, getInputProps} from 'remotion';
import {Post, POST_DEFAULT} from './look/Post';

// Проверка постобработки под Remotion: какие эффекты работают в программном WebGL и сколько стоят.
const P = getInputProps() as {post?: boolean; ao?: boolean; dof?: boolean; bloom?: boolean; smaa?: boolean};

export const PipeTest: React.FC = () => (
	<AbsoluteFill style={{backgroundColor: '#222'}}>
		<ThreeCanvas width={1920} height={1080} flat shadows camera={{fov: 40, near: 0.1, far: 100, position: [3, 2.5, 5]}} gl={{antialias: false}}>
			<color attach="background" args={['#101418']} />
			<ambientLight intensity={0.3} />
			<directionalLight position={[4, 6, 3]} intensity={2} castShadow />
			<mesh position={[0, 0.5, 0]} castShadow receiveShadow>
				<boxGeometry args={[1, 1, 1]} />
				<meshStandardMaterial color="#c44" />
			</mesh>
			<mesh position={[1.4, 0.3, -2]} castShadow>
				<boxGeometry args={[0.6, 0.6, 0.6]} />
				<meshStandardMaterial color="#4c8" emissive="#4c8" emissiveIntensity={3} />
			</mesh>
			<mesh rotation={[-Math.PI / 2, 0, 0]} receiveShadow>
				<planeGeometry args={[20, 20]} />
				<meshStandardMaterial color="#888" />
			</mesh>
			{P.post ? <Post cfg={{...POST_DEFAULT, focus: 6.2, focusRange: 1.5}} flags={P} /> : null}
		</ThreeCanvas>
	</AbsoluteFill>
);
