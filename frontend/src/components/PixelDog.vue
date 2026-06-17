<template>
  <canvas ref="dogCanvas" class="pixel-dog-canvas"></canvas>
</template>

<script setup>
import { ref, onMounted, onUnmounted } from 'vue'

const props = defineProps({
  container: {
    type: Object,
    default: null,
  },
})

const dogCanvas = ref(null)
let dogX = 0, dogY = 0, targetX = 0, targetY = 0
let frame = 0, direction = 1
let animId = null
const PIXEL = 4
const SPEED = 0.03
let containerRect = null

// Exact pixel replica of reference grid image (18 columns x 16 rows)
// 0=transparent, 2=black, 3=pink blush
// Carefully mapped row by row from the image:
const dogSprite = [
  [0,0,0,0,0,2,0,0,0,0,0,0,0,2,0,0,0,0],  // row0: col5, col13 (symmetric ears)
  [0,0,0,0,2,2,2,0,0,2,2,2,0,2,2,2,0,0],  // row1: col4-6, col9-11, col13-15
  [0,0,0,0,2,2,2,2,0,0,0,0,0,2,2,2,2,0],  // row2: col4-7, col12-16
  [0,0,0,0,2,0,0,0,0,0,0,0,0,0,2,2,2,2],  // row3: col4, col14-17
  [0,0,0,0,2,0,0,0,0,0,0,0,0,0,0,2,2,2],  // row4: col4, col15-17
  [0,0,0,0,2,0,0,0,0,0,0,0,0,0,0,2,2,0],  // row5: col4, col15-16
  [0,0,0,0,2,0,0,0,0,0,0,0,0,0,0,2,0,0],  // row6: col4, col15
  [0,0,0,0,2,0,0,0,0,0,0,0,0,0,0,0,0,0],  // row7: col4
  [0,0,0,2,2,0,0,0,0,0,0,0,0,0,0,2,2,0],  // row8: col3-4, col15-16 (removed blush)
  [0,0,0,2,0,0,0,0,2,0,0,0,0,2,0,0,2,0],  // row9: col3, col8, col13, col16
  [0,0,0,2,0,0,0,0,2,0,0,0,0,2,0,0,2,0],  // row10: col3, col8, col13, col16 (removed blush)
  [0,0,0,0,2,0,0,0,0,0,2,0,0,0,0,0,2,0],  // row11: col4, col10, col16 (removed blush)
  [0,0,0,0,0,2,2,2,2,2,2,2,2,2,0,0,0,0],  // row12: col5-13
  [0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0],  // row13
  [0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0],  // row14
  [0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0],  // row15
]

const colors = {
  0: null,
  2: '#000000',
  3: '#FFD6D6',
}

function drawSprite(ctx, sprite, x, y, scale) {
  for (let row = 0; row < sprite.length; row++) {
    for (let col = 0; col < sprite[row].length; col++) {
      const color = colors[sprite[row][col]]
      if (!color) continue
      ctx.fillStyle = color
      ctx.fillRect(x + col * scale, y + row * scale, scale, scale)
    }
  }
}

function drawDog(ctx, x, y, frame, dir) {
  const size = PIXEL
  const w = dogSprite[0].length * size
  const h = dogSprite.length * size
  const bounce = Math.sin(frame * 0.15) * 2

  ctx.save()
  ctx.translate(x + w / 2, y + h / 2 + bounce)
  ctx.scale(dir, 1)
  ctx.translate(-w / 2, -h / 2)

  drawSprite(ctx, dogSprite, 0, 0, size)

  ctx.restore()
}

function initDog() {
  if (!dogCanvas.value) return
  const canvas = dogCanvas.value
  const parent = props.container || canvas.parentElement
  if (!parent) return
  
  containerRect = parent.getBoundingClientRect()
  const w = containerRect.width
  const h = containerRect.height
  
  canvas.width = w
  canvas.height = h
  canvas.style.width = w + 'px'
  canvas.style.height = h + 'px'

  dogX = w / 2
  dogY = h / 2
  targetX = dogX
  targetY = dogY
}

function updateDog() {
  if (!dogCanvas.value) return
  const ctx = dogCanvas.value.getContext('2d')
  const w = dogCanvas.value.width
  const h = dogCanvas.value.height

  ctx.clearRect(0, 0, w, h)

  const dx = targetX - dogX
  const dy = targetY - dogY
  dogX += dx * SPEED
  dogY += dy * SPEED

  if (Math.abs(dx) > 2) {
    direction = dx > 0 ? 1 : -1
  }

  if (Math.abs(dx) > 1 || Math.abs(dy) > 1) {
    frame++
  }

  // 边界限制：确保小狗不超出页面可视区域，且不能进入底部输入框
  const dogW = dogSprite[0].length * PIXEL
  const dogH = dogSprite.length * PIXEL
  // 获取输入框高度，作为底部边界
  const inputArea = document.querySelector('.chat-input-area')
  const inputHeight = inputArea ? inputArea.offsetHeight : 100
  const maxY = h - dogH - inputHeight
  
  dogX = Math.max(0, Math.min(dogX, w - dogW))
  dogY = Math.max(0, Math.min(dogY, maxY))

  drawDog(ctx, dogX, dogY, frame, direction)
  animId = requestAnimationFrame(updateDog)
}

function onMouseMove(e) {
  if (!containerRect) return
  targetX = e.clientX - containerRect.left - 32
  targetY = e.clientY - containerRect.top - 32
}

onMounted(() => {
  initDog()
  window.addEventListener('resize', initDog)
  document.addEventListener('mousemove', onMouseMove)
  animId = requestAnimationFrame(updateDog)
})

onUnmounted(() => {
  if (animId) cancelAnimationFrame(animId)
  window.removeEventListener('resize', initDog)
  document.removeEventListener('mousemove', onMouseMove)
})
</script>

<style scoped>
.pixel-dog-canvas {
  position: absolute;
  top: 0;
  left: 0;
  pointer-events: none;
  z-index: 10;
  image-rendering: pixelated;
}
</style>