// The same viewport can play an exported shot in Air without a running Blender process.
async function openViewport(canvas, glb, meta) {
  const T = Orion3D;
  const manager = new T.LoadingManager();
  manager.setURLModifier(() => {
    throw Error("Внешние ресурсы GLB отключены");
  });
  const model = await new T.GLTFLoader(manager).parseAsync(glb, "");
  const scene = new T.Scene();
  scene.add(model.scene);
  const camera = new T.PerspectiveCamera(42, meta.aspect, 0.01, 10000);
  const mixer = new T.AnimationMixer(model.scene);
  for (const clip of model.animations) {
    const action = mixer.clipAction(clip);
    action.setLoop(T.LoopOnce, 1);
    action.clampWhenFinished = true;
    action.play();
  }
  const key = new T.DirectionalLight();
  key.position.set(3, 5, 4);
  key.intensity = 2.2;
  const fill = new T.HemisphereLight();
  fill.intensity = 1.5;
  scene.add(key, fill);
  model.scene.traverse((obj) => {
    if (obj.isSkinnedMesh) obj.frustumCulled = false;
  });
  let renderer;
  try {
    renderer = new T.WebGLRenderer({ antialias: true, alpha: true, preserveDrawingBuffer: true });
  } catch {
    throw Error("Для 3D нужен WebGL 2. Просмотр кадров доступен в списке материалов.");
  }
  renderer.setSize(960, Math.round(960 / meta.aspect), false);
  const orbit = new T.OrbitControls(camera, canvas);
  canvas.width = renderer.domElement.width;
  canvas.height = renderer.domElement.height;
  const surface = canvas.getContext("2d");
  const paint = () => {
    renderer.render(scene, camera);
    surface.clearRect(0, 0, canvas.width, canvas.height);
    surface.drawImage(renderer.domElement, 0, 0);
  };
  let frame = 0,
    free = false;
  function setShotCamera() {
    const sample = meta.cameras[frame];
    if (!sample) return;
    const [world, projection] = sample;
    new T.Matrix4().set(...world).decompose(camera.position, camera.quaternion, camera.scale);
    camera.projectionMatrix.set(...projection);
    camera.projectionMatrixInverse.copy(camera.projectionMatrix).invert();
  }
  function draw(index) {
    frame = index;
    // Blender stores key times relative to frame zero, including the first frame offset.
    for (const clip of model.animations) mixer.clipAction(clip).paused = false;
    mixer.setTime((index + meta.start) / meta.fps);
    if (!free) setShotCamera();
    paint();
  }
  function mode(unlocked) {
    free = unlocked;
    orbit.enabled = free;
    if (free) {
      if (meta.cameras[frame]) {
        setShotCamera();
        const scale = camera.projectionMatrix.elements[5];
        camera.fov = (2 * Math.atan(1 / scale) * 180) / Math.PI;
        camera.updateProjectionMatrix();
        const forward = camera.getWorldDirection(new T.Vector3());
        orbit.target.copy(camera.position).addScaledVector(forward, 2.5);
      } else {
        const bounds = new T.Box3().setFromObject(model.scene);
        bounds.getCenter(orbit.target);
        camera.position
          .copy(orbit.target)
          .addScaledVector(new T.Vector3(0.7, 0.5, 1.3), bounds.getSize(new T.Vector3()).length());
      }
      orbit.update();
    } else setShotCamera();
    paint();
  }
  orbit.addEventListener("change", paint);
  draw(0);
  mode(!meta.cameras[0]);
  return {
    draw,
    mode,
    dispose() {
      orbit.dispose();
      mixer.stopAllAction();
      model.scene.traverse((o) => {
        o.geometry?.dispose();
        o.skeleton?.dispose();
        if (o.material) for (const m of [o.material].flat()) m.dispose();
      });
      renderer.dispose();
      renderer.forceContextLoss();
    },
  };
}

async function unpackScene(bytes) {
  const stream = new Blob([bytes]).stream().pipeThrough(new DecompressionStream("gzip"));
  return new Response(stream).arrayBuffer();
}
