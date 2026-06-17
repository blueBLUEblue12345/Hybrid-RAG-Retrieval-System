import { ref, onMounted, onUnmounted, watch } from 'vue'

function calcPupil(eyeEl, maxDist = 5) {
  const rect = eyeEl.getBoundingClientRect()
  const cx = rect.left + rect.width / 2
  const cy = rect.top + rect.height / 2
  const dx = mouseX - cx
  const dy = mouseY - cy
  const dist = Math.min(Math.sqrt(dx * dx + dy * dy), maxDist)
  const angle = Math.atan2(dy, dx)
  return { x: Math.cos(angle) * dist, y: Math.sin(angle) * dist }
}

function calcCharPos(charEl) {
  if (!charEl) return { faceX: 0, faceY: 0, bodySkew: 0 }
  const rect = charEl.getBoundingClientRect()
  const cx = rect.left + rect.width / 2
  const cy = rect.top + rect.height / 3
  const dx = mouseX - cx
  const dy = mouseY - cy
  return {
    faceX: Math.max(-15, Math.min(15, dx / 20)),
    faceY: Math.max(-10, Math.min(10, dy / 30)),
    bodySkew: Math.max(-6, Math.min(6, -dx / 120)),
  }
}

let mouseX = 0
let mouseY = 0

export function useLoginAnimation(password) {
  const isTyping = ref(false)
  const showPassword = ref(false)
  let isLookingAtEachOther = false
  let isPurplePeeking = false
  let purpleBlinking = false
  let blackBlinking = false
  let peekTimeout = null
  let animFrame = null

  const scheduleBlink = (getter, setter) => {
    const delay = Math.random() * 4000 + 3000
    setTimeout(() => {
      setter(true)
      setTimeout(() => {
        setter(false)
        scheduleBlink(getter, setter)
      }, 150)
    }, delay)
  }

  const animateCharacters = () => {
    const stage = document.getElementById('charactersStage')
    if (!stage) { animFrame = requestAnimationFrame(animateCharacters); return }

    const purple = document.getElementById('charPurple')
    const black = document.getElementById('charBlack')
    const orange = document.getElementById('charOrange')
    const yellow = document.getElementById('charYellow')
    const pwdVal = password.value

    const purplePos = calcCharPos(purple)
    const blackPos = calcCharPos(black)
    const orangePos = calcCharPos(orange)
    const yellowPos = calcCharPos(yellow)

    if (purple) {
      let pTransform = showPassword.value && pwdVal.length > 0
        ? 'skewX(0deg)'
        : isTyping.value || pwdVal.length > 0
          ? `skewX(${purplePos.bodySkew - 12}deg) translateX(40px)`
          : `skewX(${purplePos.bodySkew}deg)`
      purple.style.transform = pTransform
      purple.style.height = isTyping.value || pwdVal.length > 0 ? '420px' : '380px'
      const pEyes = purple.querySelector('.char-eyes')
      if (pEyes) {
        let el = isLookingAtEachOther ? '55px' : `${40 + purplePos.faceX}px`
        let et = isLookingAtEachOther ? '65px' : `${36 + purplePos.faceY}px`
        if (showPassword.value && pwdVal.length > 0) { el = '20px'; et = '35px' }
        pEyes.style.left = el; pEyes.style.top = et
      }
      ;['purpleEyeL', 'purpleEyeR'].forEach(id => {
        const eye = document.getElementById(id)
        if (!eye) return
        const pupil = eye.querySelector('.pupil')
        if (!pupil) return
        purpleBlinking ? eye.classList.add('blinking') : eye.classList.remove('blinking')
        let fx, fy
        if (showPassword.value && pwdVal.length > 0) { fx = isPurplePeeking ? 4 : -4; fy = isPurplePeeking ? 5 : -4 }
        else if (isLookingAtEachOther) { fx = 3; fy = 4 }
        else { const p = calcPupil(eye, 5); fx = p.x; fy = p.y }
        pupil.style.transform = `translate(${fx}px, ${fy}px)`
      })
    }

    if (black) {
      let bTransform = showPassword.value && pwdVal.length > 0
        ? 'skewX(0deg)'
        : isLookingAtEachOther
          ? `skewX(${blackPos.bodySkew * 1.5 + 10}deg) translateX(20px)`
          : isTyping.value || pwdVal.length > 0
            ? `skewX(${blackPos.bodySkew * 1.5}deg)`
            : `skewX(${blackPos.bodySkew}deg)`
      black.style.transform = bTransform
      const bEyes = black.querySelector('.char-eyes')
      if (bEyes) {
        let el = showPassword.value && pwdVal.length > 0 ? '10px' : isLookingAtEachOther ? '32px' : `${24 + blackPos.faceX}px`
        let et = showPassword.value && pwdVal.length > 0 ? '28px' : isLookingAtEachOther ? '12px' : `${30 + blackPos.faceY}px`
        bEyes.style.left = el; bEyes.style.top = et
      }
      ;['blackEyeL', 'blackEyeR'].forEach(id => {
        const eye = document.getElementById(id)
        if (!eye) return
        const pupil = eye.querySelector('.pupil')
        if (!pupil) return
        blackBlinking ? eye.classList.add('blinking') : eye.classList.remove('blinking')
        let fx, fy
        if (showPassword.value && pwdVal.length > 0) { fx = -4; fy = -4 }
        else if (isLookingAtEachOther) { fx = 0; fy = -4 }
        else { const p = calcPupil(eye, 4); fx = p.x; fy = p.y }
        pupil.style.transform = `translate(${fx}px, ${fy}px)`
      })
    }

    if (orange) {
      orange.style.transform = showPassword.value && pwdVal.length > 0 ? 'skewX(0deg)' : `skewX(${orangePos.bodySkew}deg)`
      const oEyes = orange.querySelector('.char-eyes')
      if (oEyes) {
        let el = showPassword.value && pwdVal.length > 0 ? '50px' : `${75 + (orangePos.faceX || 0)}px`
        let et = showPassword.value && pwdVal.length > 0 ? '85px' : `${80 + (orangePos.faceY || 0)}px`
        oEyes.style.left = el; oEyes.style.top = et
      }
      ;['orangePupilL', 'orangePupilR'].forEach(id => {
        const pupil = document.getElementById(id)
        if (!pupil) return
        let fx, fy
        if (showPassword.value && pwdVal.length > 0) { fx = -5; fy = -4 }
        else {
          const rect = pupil.parentElement.getBoundingClientRect()
          const cx = rect.left + rect.width / 2
          const cy = rect.top + rect.height / 2
          const dx = mouseX - cx
          const dy = mouseY - cy
          const dist = Math.min(Math.sqrt(dx * dx + dy * dy), 5)
          const angle = Math.atan2(dy, dx)
          fx = Math.cos(angle) * dist
          fy = Math.sin(angle) * dist
        }
        pupil.style.transform = `translate(${fx}px, ${fy}px)`
      })
    }

    if (yellow) {
      yellow.style.transform = showPassword.value && pwdVal.length > 0 ? 'skewX(0deg)' : `skewX(${yellowPos.bodySkew}deg)`
      const yEyes = yellow.querySelector('.char-eyes')
      if (yEyes) {
        let el = showPassword.value && pwdVal.length > 0 ? '20px' : `${46 + (yellowPos.faceX || 0)}px`
        let et = showPassword.value && pwdVal.length > 0 ? '35px' : `${36 + (yellowPos.faceY || 0)}px`
        yEyes.style.left = el; yEyes.style.top = et
      }
      ;['yellowPupilL', 'yellowPupilR'].forEach(id => {
        const pupil = document.getElementById(id)
        if (!pupil) return
        let fx, fy
        if (showPassword.value && pwdVal.length > 0) { fx = -5; fy = -4 }
        else {
          const rect = pupil.parentElement.getBoundingClientRect()
          const cx = rect.left + rect.width / 2
          const cy = rect.top + rect.height / 2
          const dx = mouseX - cx
          const dy = mouseY - cy
          const dist = Math.min(Math.sqrt(dx * dx + dy * dy), 5)
          const angle = Math.atan2(dy, dx)
          fx = Math.cos(angle) * dist
          fy = Math.sin(angle) * dist
        }
        pupil.style.transform = `translate(${fx}px, ${fy}px)`
      })
      const mouth = yellow.querySelector('.char-mouth')
      if (mouth) {
        mouth.style.left = showPassword.value && pwdVal.length > 0 ? '10px' : `${34 + (yellowPos.faceX || 0)}px`
        mouth.style.top = showPassword.value && pwdVal.length > 0 ? '88px' : `${80 + (yellowPos.faceY || 0)}px`
      }
    }

    animFrame = requestAnimationFrame(animateCharacters)
  }

  const schedulePeek = () => {
    if (peekTimeout) clearTimeout(peekTimeout)
    if (password.value.length > 0 && showPassword.value) {
      peekTimeout = setTimeout(() => {
        isPurplePeeking = true
        setTimeout(() => { isPurplePeeking = false; schedulePeek() }, 800)
      }, Math.random() * 3000 + 2000)
    }
  }

  const onEmailFocus = () => { isTyping.value = true }
  const onEmailBlur = () => { isTyping.value = false }
  const onPasswordFocus = () => { isTyping.value = true; isLookingAtEachOther = true; setTimeout(() => { isLookingAtEachOther = false }, 800) }
  const onPasswordBlur = () => { isTyping.value = false }

  watch(showPassword, (val) => {
    if (val) schedulePeek()
  })

  onMounted(() => {
    document.addEventListener('mousemove', (e) => { mouseX = e.clientX; mouseY = e.clientY })
    scheduleBlink(() => purpleBlinking, v => purpleBlinking = v)
    scheduleBlink(() => blackBlinking, v => blackBlinking = v)
    animFrame = requestAnimationFrame(animateCharacters)
  })

  onUnmounted(() => {
    if (animFrame) cancelAnimationFrame(animFrame)
    if (peekTimeout) clearTimeout(peekTimeout)
  })

  return { isTyping, showPassword, onEmailFocus, onEmailBlur, onPasswordFocus, onPasswordBlur }
}
