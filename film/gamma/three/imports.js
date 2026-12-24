import * as T from 'three';
import {OrbitControls} from 'three/addons/controls/OrbitControls.js';
import {RoundedBoxGeometry} from 'three/addons/geometries/RoundedBoxGeometry.js';
const $=id=>document.getElementById(id);
const scene=$('scene'),ice='#b9f4f9',white='#eafaff',mint='#55f7c7',dark='#0b1521',amber='#ff994a';
const {sin,cos,PI}=Math, V=(...a)=>new T.Vector3(...a), up=V(0,1,0);
