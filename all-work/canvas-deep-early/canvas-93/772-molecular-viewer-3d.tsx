// File: src/components/MolecularViewer3D.tsx
import React, { useRef, useEffect, useState } from 'react';
import * as THREE from 'three';
import { OrbitControls } from 'three/examples/jsm/controls/OrbitControls';
import { CSS2DRenderer, CSS2DObject } from 'three/examples/jsm/renderers/CSS2DRenderer';

interface Atom {
  element: string;
  x: number;
  y: number;
  z: number;
}

interface Bond {
  atom1: number;
  atom2: number;
  order: number;
}

interface MolecularViewer3DProps {
  tshCode: string;
  atoms?: Atom[];
  bonds?: Bond[];
  width?: number;
  height?: number;
}

const MolecularViewer3D: React.FC<MolecularViewer3DProps> = ({
  tshCode,
  atoms = [],
  bonds = [],
  width = 600,
  height = 400
}) => {
  const mountRef = useRef<HTMLDivElement>(null);
  const [loading, setLoading] = useState(true);

  // Element colors (CPK coloring)
  const elementColors: { [key: string]: number } = {
    'H': 0xFFFFFF,  // White
    'C': 0x808080,  // Grey
    'N': 0x0000FF,  // Blue
    'O': 0xFF0000,  // Red
    'F': 0x00FF00,  // Green
    'Cl': 0x00FF00, // Green
    'Br': 0x800000, // Brown
    'I': 0x800080,  // Purple
    'S': 0xFFFF00,  // Yellow
    'P': 0xFF8000,  // Orange
  };

  // Element radii (van der Waals, scaled)
  const elementRadii: { [key: string]: number } = {
    'H': 0.3, 'C': 0.7, 'N': 0.65, 'O': 0.6,
    'F': 0.5, 'Cl': 1.0, 'Br': 1.2, 'I': 1.4,
    'S': 1.0, 'P': 1.0
  };

  useEffect(() => {
    if (!mountRef.current) return;

    // Scene setup
    const scene = new THREE.Scene();
    scene.background = new THREE.Color(0x0a0a1a);
    
    // Camera
    const camera = new THREE.PerspectiveCamera(50, width / height, 0.1, 1000);
    camera.position.set(10, 10, 10);
    
    // Renderers
    const renderer = new THREE.WebGLRenderer({ antialias: true });
    renderer.setSize(width, height);
    renderer.shadowMap.enabled = true;
    
    const labelRenderer = new CSS2DRenderer();
    labelRenderer.setSize(width, height);
    labelRenderer.domElement.style.position = 'absolute';
    labelRenderer.domElement.style.top = '0';
    labelRenderer.domElement.style.pointerEvents = 'none';
    
    // Controls
    const controls = new OrbitControls(camera, renderer.domElement);
    controls.enableDamping = true;
    
    // Lighting
    const ambientLight = new THREE.AmbientLight(0xffffff, 0.6);
    scene.add(ambientLight);
    
    const directionalLight = new THREE.DirectionalLight(0xffffff, 0.8);
    directionalLight.position.set(10, 20, 15);
    directionalLight.castShadow = true;
    scene.add(directionalLight);
    
    // Add atoms
    const atomObjects: THREE.Mesh[] = [];
    const atomLabels: CSS2DObject[] = [];
    
    atoms.forEach((atom, index) => {
      const radius = elementRadii[atom.element] || 0.5;
      const color = elementColors[atom.element] || 0x888888;
      
      // Create sphere for atom
      const geometry = new THREE.SphereGeometry(radius, 32, 32);
      const material = new THREE.MeshPhongMaterial({ 
        color,
        shininess: 100,
        specular: 0x222222
      });
      
      const sphere = new THREE.Mesh(geometry, material);
      sphere.position.set(atom.x, atom.y, atom.z);
      sphere.userData = { element: atom.element, index };
      scene.add(sphere);
      atomObjects.push(sphere);
      
      // Create label
      const labelDiv = document.createElement('div');
      labelDiv.className = 'atom-label';
      labelDiv.textContent = atom.element;
      labelDiv.style.color = '#ffffff';
      labelDiv.style.fontSize = '12px';
      labelDiv.style.fontFamily = 'monospace';
      labelDiv.style.textShadow = '0 0 3px #000000';
      
      const label = new CSS2DObject(labelDiv);
      label.position.set(atom.x, atom.y + radius + 0.3, atom.z);
      scene.add(label);
      atomLabels.push(label);
    });
    
    // Add bonds
    bonds.forEach(bond => {
      if (bond.atom1 >= atoms.length || bond.atom2 >= atoms.length) return;
      
      const atom1 = atoms[bond.atom1];
      const atom2 = atoms[bond.atom2];
      
      // Calculate bond position and direction
      const start = new THREE.Vector3(atom1.x, atom1.y, atom1.z);
      const end = new THREE.Vector3(atom2.x, atom2.y, atom2.z);
      const distance = start.distanceTo(end);
      
      // Create cylinder for bond
      const geometry = new THREE.CylinderGeometry(0.1, 0.1, distance, 8);
      geometry.rotateZ(Math.PI / 2);
      
      const material = new THREE.MeshPhongMaterial({ 
        color: 0xCCCCCC,
        shininess: 30
      });
      
      const cylinder = new THREE.Mesh(geometry, material);
      
      // Position cylinder between atoms
      const midPoint = new THREE.Vector3().addVectors(start, end).multiplyScalar(0.5);
      cylinder.position.copy(midPoint);
      
      // Align cylinder with bond direction
      cylinder.lookAt(end);
      cylinder.rotateX(Math.PI / 2);
      
      scene.add(cylinder);
      
      // Add additional cylinders for double/triple bonds
      if (bond.order > 1) {
        const offset = 0.15;
        for (let i = 0; i < bond.order - 1; i++) {
          const offsetGeometry = new THREE.CylinderGeometry(0.07, 0.07, distance, 8);
          offsetGeometry.rotateZ(Math.PI / 2);
          
          const offsetCylinder = new THREE.Mesh(offsetGeometry, material);
          offsetCylinder.position.copy(midPoint);
          
          // Offset perpendicular to bond direction
          const direction = new THREE.Vector3().subVectors(end, start).normalize();
          const perpendicular = new THREE.Vector3(-direction.y, direction.x, 0).normalize();
          const offsetAmount = offset * (i - (bond.order - 2) / 2);
          
          offsetCylinder.position.add(perpendicular.multiplyScalar(offsetAmount));
          offsetCylinder.lookAt(end.clone().add(perpendicular.multiplyScalar(offsetAmount)));
          offsetCylinder.rotateX(Math.PI / 2);
          
          scene.add(offsetCylinder);
        }
      }
    });
    
    // Add coordinate axes (for reference)
    const axesHelper = new THREE.AxesHelper(5);
    scene.add(axesHelper);
    
    // Add grid helper
    const gridHelper = new THREE.GridHelper(20, 20, 0x444444, 0x222222);
    scene.add(gridHelper);
    
    // Animation loop
    const animate = () => {
      requestAnimationFrame(animate);
      controls.update();
      renderer.render(scene, camera);
      labelRenderer.render(scene, camera);
    };
    animate();
    
    // Mount elements
    mountRef.current.appendChild(renderer.domElement);
    mountRef.current.appendChild(labelRenderer.domElement);
    
    setLoading(false);
    
    // Cleanup
    return () => {
      if (mountRef.current) {
        mountRef.current.removeChild(renderer.domElement);
        mountRef.current.removeChild(labelRenderer.domElement);
      }
      renderer.dispose();
    };
  }, [tshCode, atoms, bonds, width, height]);

  return (
    <div className="molecular-viewer">
      <div className="viewer-header">
        <h3>TSH: {tshCode}</h3>
        {loading && <span className="loading">Loading 3D visualization...</span>}
      </div>
      <div 
        ref={mountRef} 
        style={{ 
          width: `${width}px`, 
          height: `${height}px`,
          position: 'relative',
          border: '1px solid #333',
          borderRadius: '8px'
        }}
      />
      <div className="viewer-controls">
        <div className="legend">
          <span className="legend-item">
            <span className="color-box" style={{ backgroundColor: '#808080' }}></span>
            Carbon (C)
          </span>
          <span className="legend-item">
            <span className="color-box" style={{ backgroundColor: '#0000FF' }}></span>
            Nitrogen (N)
          </span>
          <span className="legend-item">
            <span className="color-box" style={{ backgroundColor: '#FF0000' }}></span>
            Oxygen (O)
          </span>
          <span className="legend-item">
            <span className="color-box" style={{ backgroundColor: '#00FF00' }}></span>
            Halogens (F, Cl)
          </span>
        </div>
      </div>
    </div>
  );
};

export default MolecularViewer3D;