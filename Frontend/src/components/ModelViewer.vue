<template>
  <div class="model-viewer">
    <div ref="container" class="viewer-container"></div>
    <div class="viewer-controls">
      <v-btn
        color="primary"
        variant="outlined"
        size="small"
        @click="resetCamera"
        class="mr-2"
      >
        <v-icon left>mdi-camera-reset</v-icon>
        重置视角
      </v-btn>
      <v-btn
        color="primary"
        variant="outlined"
        size="small"
        @click="toggleWireframe"
        class="mr-2"
      >
        <v-icon left>mdi-grid</v-icon>
        {{ wireframe ? '实体模式' : '线框模式' }}
      </v-btn>
      <v-btn
        color="primary"
        variant="outlined"
        size="small"
        @click="toggleAnimation"
      >
        <v-icon left>{{ animation ? 'mdi-pause' : 'mdi-play' }}</v-icon>
        {{ animation ? '停止旋转' : '开始旋转' }}
      </v-btn>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted, onUnmounted, watch } from 'vue'
import * as THREE from 'three'
import { OBJLoader } from 'three/examples/jsm/loaders/OBJLoader.js'
import { STLLoader } from 'three/examples/jsm/loaders/STLLoader.js'
import { OrbitControls } from 'three/examples/jsm/controls/OrbitControls.js'

interface Props {
  modelUrl: string
  fileType: 'obj' | 'stl'
}

const props = defineProps<Props>()

const container = ref<HTMLElement>()
const wireframe = ref(false)
const animation = ref(false)

let scene: THREE.Scene
let camera: THREE.PerspectiveCamera
let renderer: THREE.WebGLRenderer
let controls: OrbitControls
let model: THREE.Group | THREE.Mesh
let animationId: number

// 初始化Three.js场景
const initScene = () => {
  if (!container.value) return

  // 创建场景
  scene = new THREE.Scene()
  scene.background = new THREE.Color(0xf0f0f0)

  // 创建相机
  const width = container.value.clientWidth
  const height = container.value.clientHeight
  camera = new THREE.PerspectiveCamera(75, width / height, 0.1, 1000)
  camera.position.set(0, 0, 5)

  // 创建渲染器
  renderer = new THREE.WebGLRenderer({ antialias: true })
  renderer.setSize(width, height)
  renderer.shadowMap.enabled = true
  renderer.shadowMap.type = THREE.PCFSoftShadowMap
  container.value.appendChild(renderer.domElement)

  // 创建控制器
  controls = new OrbitControls(camera, renderer.domElement)
  controls.enableDamping = true
  controls.dampingFactor = 0.05

  // 添加光源
  const ambientLight = new THREE.AmbientLight(0x404040, 0.6)
  scene.add(ambientLight)

  const directionalLight = new THREE.DirectionalLight(0xffffff, 0.8)
  directionalLight.position.set(10, 10, 5)
  directionalLight.castShadow = true
  scene.add(directionalLight)

  const pointLight = new THREE.PointLight(0xffffff, 0.5)
  pointLight.position.set(-10, -10, -5)
  scene.add(pointLight)

  // 添加网格辅助线
  const gridHelper = new THREE.GridHelper(10, 10)
  scene.add(gridHelper)

  // 添加坐标轴辅助
  const axesHelper = new THREE.AxesHelper(2)
  scene.add(axesHelper)
}

// 加载模型
const loadModel = async () => {
  if (!props.modelUrl) return

  try {
    if (props.fileType === 'obj') {
      const loader = new OBJLoader()
      model = await new Promise((resolve, reject) => {
        loader.load(
          props.modelUrl,
          (object) => resolve(object),
          undefined,
          (error) => reject(error)
        )
      })
    } else if (props.fileType === 'stl') {
      const loader = new STLLoader()
      const geometry = await new Promise((resolve, reject) => {
        loader.load(
          props.modelUrl,
          (geometry) => resolve(geometry),
          undefined,
          (error) => reject(error)
        )
      })
      
      const material = new THREE.MeshPhongMaterial({ 
        color: 0x156289,
        emissive: 0x072534,
        side: THREE.DoubleSide,
        flatShading: true
      })
      model = new THREE.Mesh(geometry as THREE.BufferGeometry, material)
    }

    if (model) {
      // 计算模型边界框并居中
      const box = new THREE.Box3().setFromObject(model)
      const center = box.getCenter(new THREE.Vector3())
      const size = box.getSize(new THREE.Vector3())
      
      model.position.sub(center)
      
      // 调整相机位置以适应模型
      const maxDim = Math.max(size.x, size.y, size.z)
      const fov = camera.fov * (Math.PI / 180)
      let cameraZ = Math.abs(maxDim / 2 / Math.tan(fov / 2))
      camera.position.set(cameraZ, cameraZ, cameraZ)
      camera.lookAt(0, 0, 0)
      
      scene.add(model)
      controls.update()
    }
  } catch (error) {
    console.error('加载模型失败:', error)
  }
}

// 渲染循环
const animate = () => {
  animationId = requestAnimationFrame(animate)
  
  if (animation.value && model) {
    model.rotation.y += 0.01
  }
  
  controls.update()
  renderer.render(scene, camera)
}

// 重置相机
const resetCamera = () => {
  if (model) {
    const box = new THREE.Box3().setFromObject(model)
    const size = box.getSize(new THREE.Vector3())
    const maxDim = Math.max(size.x, size.y, size.z)
    const fov = camera.fov * (Math.PI / 180)
    let cameraZ = Math.abs(maxDim / 2 / Math.tan(fov / 2))
    camera.position.set(cameraZ, cameraZ, cameraZ)
    camera.lookAt(0, 0, 0)
    controls.reset()
  }
}

// 切换线框模式
const toggleWireframe = () => {
  if (model) {
    wireframe.value = !wireframe.value
    if (model instanceof THREE.Mesh) {
      const material = model.material as THREE.MeshBasicMaterial | THREE.MeshPhongMaterial
      if (material) {
        material.wireframe = wireframe.value
      }
    } else if (model instanceof THREE.Group) {
      model.traverse((child) => {
        if (child instanceof THREE.Mesh) {
          const material = child.material as THREE.MeshBasicMaterial | THREE.MeshPhongMaterial
          if (material) {
            material.wireframe = wireframe.value
          }
        }
      })
    }
  }
}

// 切换动画
const toggleAnimation = () => {
  animation.value = !animation.value
}

// 处理窗口大小变化
const handleResize = () => {
  if (!container.value || !camera || !renderer) return
  
  const width = container.value.clientWidth
  const height = container.value.clientHeight
  
  camera.aspect = width / height
  camera.updateProjectionMatrix()
  renderer.setSize(width, height)
}

// 监听模型URL变化
watch(() => props.modelUrl, () => {
  if (props.modelUrl) {
    loadModel()
  }
})

// 组件挂载
onMounted(() => {
  initScene()
  loadModel()
  animate()
  
  window.addEventListener('resize', handleResize)
})

// 组件卸载
onUnmounted(() => {
  if (animationId) {
    cancelAnimationFrame(animationId)
  }
  
  if (renderer && container.value) {
    container.value.removeChild(renderer.domElement)
  }
  
  window.removeEventListener('resize', handleResize)
})
</script>

<style scoped>
.model-viewer {
  width: 100%;
  height: 100%;
  position: relative;
}

.viewer-container {
  width: 100%;
  height: 400px;
  border-radius: 8px;
  overflow: hidden;
}

.viewer-controls {
  position: absolute;
  bottom: 16px;
  left: 16px;
  z-index: 10;
}
</style> 