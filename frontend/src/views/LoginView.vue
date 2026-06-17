<template>
  <div class="login-container" id="loginPage">
    <div class="login-left">
      <div class="login-brand">
        <div class="login-brand-icon">✦</div>
        <span>RAG 对话系统</span>
      </div>

      <div class="login-characters">
        <div class="characters-stage" id="charactersStage">
          <div class="character char-purple" id="charPurple">
            <div class="char-eyes">
              <div class="eyeball" id="purpleEyeL"><div class="pupil"></div></div>
              <div class="eyeball" id="purpleEyeR"><div class="pupil"></div></div>
            </div>
          </div>
          <div class="character char-black" id="charBlack">
            <div class="char-eyes">
              <div class="eyeball" id="blackEyeL"><div class="pupil"></div></div>
              <div class="eyeball" id="blackEyeR"><div class="pupil"></div></div>
            </div>
          </div>
          <div class="character char-orange" id="charOrange">
            <div class="char-eyes">
              <div class="pupil" id="orangePupilL"></div>
              <div class="pupil" id="orangePupilR"></div>
            </div>
          </div>
          <div class="character char-yellow" id="charYellow">
            <div class="char-eyes">
              <div class="pupil" id="yellowPupilL"></div>
              <div class="pupil" id="yellowPupilR"></div>
            </div>
            <div class="char-mouth"></div>
          </div>
        </div>
      </div>

      <div class="login-footer-links">
        <a href="#">隐私政策</a>
        <a href="#">服务条款</a>
        <a href="#">联系我们</a>
      </div>
      <div class="login-deco login-deco-1"></div>
      <div class="login-deco login-deco-2"></div>
    </div>

    <div class="login-right">
      <div class="login-form-wrapper">
        <div class="login-mobile-logo">
          <div class="login-mobile-logo-icon">✦</div>
          <span>RAG 对话系统</span>
        </div>

        <div class="login-header">
          <h1>{{ isRegister ? '创建账号' : '欢迎回来' }}</h1>
          <p>{{ isRegister ? '填写以下信息注册' : '请输入您的账号信息登录' }}</p>
        </div>

        <form class="login-form" @submit.prevent="handleSubmit">
          <div class="form-field">
            <label>用户名</label>
            <input type="text" class="form-input" v-model="username" placeholder="请输入用户名" @focus="onEmailFocus" @blur="onEmailBlur" autocomplete="off">
          </div>

          <div class="form-field" v-if="isRegister">
            <label>邮箱</label>
            <input type="email" class="form-input" v-model="email" placeholder="请输入邮箱" autocomplete="off">
          </div>

          <div class="form-field">
            <label>密码</label>
            <div class="form-input-wrapper">
              <input :type="showPassword ? 'text' : 'password'" class="form-input form-input-password" v-model="password" placeholder="请输入密码" @focus="onPasswordFocus" @blur="onPasswordBlur">
              <button type="button" class="password-toggle" @click="showPassword = !showPassword">{{ showPassword ? '🙈' : '👁' }}</button>
            </div>
          </div>

          <div class="form-options" v-if="!isRegister">
            <label class="form-remember">
              <input type="checkbox" v-model="rememberMe"> 记住登录状态
            </label>
            <a href="#" class="form-forgot">忘记密码？</a>
          </div>

          <div class="form-error" :class="{ show: errorMsg }">{{ errorMsg }}</div>

          <button type="submit" class="btn-login" :class="{ loading: isLoading }" :disabled="isLoading">
            <span class="btn-text">{{ isRegister ? '注 册' : '登 录' }}</span>
            <div class="btn-spinner"></div>
          </button>

          <div class="login-divider">或</div>

          <button type="button" class="btn-social">
            <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
              <rect x="2" y="4" width="20" height="16" rx="2"/>
              <path d="M22 7l-8.97 5.7a1.94 1.94 0 01-2.06 0L2 7"/>
            </svg>
            使用邮箱快捷登录
          </button>
        </form>

        <div class="login-signup">
          {{ isRegister ? '已有账号？' : '还没有账号？' }}
          <a href="#" @click.prevent="isRegister = !isRegister">{{ isRegister ? '立即登录' : '立即注册' }}</a>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { useAuthStore } from '@/stores/auth'
import { useLoginAnimation } from '@/composables/useLoginAnimation'
import { parseError } from '@/utils/format'

const router = useRouter()
const authStore = useAuthStore()

const isRegister = ref(false)
const username = ref('admin')
const email = ref('')
const password = ref('admin123')
const rememberMe = ref(true)
const isLoading = ref(false)
const errorMsg = ref('')

const { showPassword, onEmailFocus, onEmailBlur, onPasswordFocus, onPasswordBlur } = useLoginAnimation(password)

const handleSubmit = async () => {
  isLoading.value = true
  errorMsg.value = ''
  try {
    if (isRegister.value) {
      await authStore.register(username.value, email.value, password.value)
    } else {
      await authStore.login(username.value, password.value)
    }
    router.push({ name: 'Chat' })
  } catch (err) {
    errorMsg.value = parseError(err)
  } finally {
    isLoading.value = false
  }
}
</script>

<style scoped>
.login-container { min-height: 100vh; display: flex; background: var(--bg-primary); }
.login-left { flex: 1; display: none; flex-direction: column; justify-content: space-between; background: linear-gradient(135deg, #5a5a6e 0%, #3a3a4e 50%, #2a2a3e 100%); padding: 32px; position: relative; overflow: hidden; }
@media (min-width: 1024px) { .login-left { display: flex; } }
.login-brand { position: relative; z-index: 2; display: flex; align-items: center; gap: 10px; font-size: 16px; font-weight: 600; color: #ffffff; }
.login-brand-icon { width: 36px; height: 36px; border-radius: 8px; background: rgba(255,255,255,0.12); backdrop-filter: blur(8px); display: flex; align-items: center; justify-content: center; font-size: 18px; color: #fff; }
.login-characters { position: relative; z-index: 2; display: flex; align-items: flex-end; justify-content: center; height: 420px; }
.characters-stage { position: relative; width: 500px; height: 400px; }
.character { position: absolute; bottom: 0; transition: all 0.7s cubic-bezier(0.4, 0, 0.2, 1); transform-origin: bottom center; }
.char-purple { left: 60px; width: 160px; height: 380px; background: #6C3FF5; border-radius: 10px 10px 0 0; z-index: 1; }
.char-black { left: 210px; width: 110px; height: 290px; background: #2D2D2D; border-radius: 8px 8px 0 0; z-index: 2; }
.char-orange { left: 0px; width: 220px; height: 180px; background: #FF9B6B; border-radius: 110px 110px 0 0; z-index: 3; }
.char-yellow { left: 280px; width: 130px; height: 210px; background: #E8D754; border-radius: 65px 65px 0 0; z-index: 4; }
.char-eyes { position: absolute; display: flex; gap: 12px; transition: all 0.7s cubic-bezier(0.4, 0, 0.2, 1); }
.char-purple .char-eyes { left: 40px; top: 36px; gap: 28px; }
.char-black .char-eyes { left: 24px; top: 30px; gap: 20px; }
.char-orange .char-eyes { left: 75px; top: 80px; gap: 28px; }
.char-yellow .char-eyes { left: 46px; top: 36px; gap: 20px; }
.eyeball { width: 18px; height: 18px; background: #ffffff; border-radius: 50%; display: flex; align-items: center; justify-content: center; transition: height 0.15s ease; overflow: hidden; }
.eyeball.blinking { height: 2px; }
.pupil { width: 7px; height: 7px; background: #2D2D2D; border-radius: 50%; transition: transform 0.1s ease-out; }
.char-orange .pupil, .char-yellow .pupil { width: 12px; height: 12px; }
.char-mouth { position: absolute; width: 70px; height: 4px; background: #2D2D2D; border-radius: 2px; transition: all 0.2s ease-out; }
.char-yellow .char-mouth { left: 34px; top: 80px; }
.login-deco { position: absolute; border-radius: 50%; pointer-events: none; }
.login-deco-1 { top: 20%; right: 20%; width: 200px; height: 200px; background: rgba(255,255,255,0.06); filter: blur(60px); }
.login-deco-2 { bottom: 20%; left: 15%; width: 280px; height: 280px; background: rgba(255,255,255,0.04); filter: blur(80px); }
.login-footer-links { position: relative; z-index: 2; display: flex; gap: 24px; font-size: 13px; color: rgba(255,255,255,0.5); }
.login-footer-links a { color: inherit; text-decoration: none; transition: color 0.2s; }
.login-footer-links a:hover { color: #fff; }
.login-right { flex: 1; display: flex; align-items: center; justify-content: center; padding: 40px 32px; background: var(--bg-secondary); }
.login-form-wrapper { width: 100%; max-width: 420px; }
.login-mobile-logo { display: flex; align-items: center; justify-content: center; gap: 10px; margin-bottom: 48px; font-size: 18px; font-weight: 600; }
@media (min-width: 1024px) { .login-mobile-logo { display: none; } }
.login-mobile-logo-icon { width: 36px; height: 36px; border-radius: 8px; background: var(--bg-tertiary); display: flex; align-items: center; justify-content: center; font-size: 18px; }
.login-header { text-align: center; margin-bottom: 40px; }
.login-header h1 { font-size: 30px; font-weight: 700; letter-spacing: -0.5px; margin-bottom: 8px; }
.login-header p { color: var(--text-secondary); font-size: 14px; }
.login-form { display: flex; flex-direction: column; gap: 20px; }
.form-field { display: flex; flex-direction: column; gap: 8px; }
.form-field label { font-size: 13px; font-weight: 500; color: var(--text-secondary); }
.form-input-wrapper { position: relative; }
.form-input { width: 100%; padding: 14px 16px; border: 1px solid var(--border-light); border-radius: var(--radius-sm); font-size: 15px; transition: var(--transition); background: var(--bg-primary); height: 48px; }
.form-input:focus { outline: none; border-color: var(--accent-medium); background: var(--bg-secondary); box-shadow: 0 0 0 3px rgba(99, 99, 102, 0.1); }
.form-input-password { padding-right: 44px; }
.password-toggle { position: absolute; right: 12px; top: 50%; transform: translateY(-50%); background: none; border: none; cursor: pointer; color: var(--text-tertiary); font-size: 18px; padding: 4px; transition: color 0.2s; }
.password-toggle:hover { color: var(--text-primary); }
.form-options { display: flex; align-items: center; justify-content: space-between; }
.form-remember { display: flex; align-items: center; gap: 8px; font-size: 13px; color: var(--text-secondary); cursor: pointer; }
.form-remember input[type="checkbox"] { width: 16px; height: 16px; cursor: pointer; accent-color: var(--accent-medium); }
.form-forgot { font-size: 13px; color: var(--accent-medium); text-decoration: none; font-weight: 500; }
.form-forgot:hover { text-decoration: underline; }
.form-error { padding: 12px 16px; font-size: 13px; color: #ef4444; background: rgba(239, 68, 68, 0.06); border: 1px solid rgba(239, 68, 68, 0.15); border-radius: var(--radius-sm); display: none; }
.form-error.show { display: block; }
.btn-login { width: 100%; height: 48px; border: none; border-radius: var(--radius-sm); font-size: 15px; font-weight: 600; cursor: pointer; background: var(--text-primary); color: #ffffff; transition: var(--transition); position: relative; overflow: hidden; }
.btn-login:hover:not(:disabled) { background: var(--accent-dark); transform: translateY(-1px); box-shadow: var(--shadow-md); }
.btn-login:disabled { opacity: 0.7; cursor: not-allowed; }
.btn-login .btn-text { transition: opacity 0.2s; }
.btn-login.loading .btn-text { opacity: 0; }
.btn-login .btn-spinner { position: absolute; top: 50%; left: 50%; transform: translate(-50%, -50%); width: 20px; height: 20px; border: 2px solid rgba(255,255,255,0.3); border-top-color: #fff; border-radius: 50%; opacity: 0; animation: none; }
.btn-login.loading .btn-spinner { opacity: 1; animation: spin 0.6s linear infinite; }
@keyframes spin { to { transform: translate(-50%, -50%) rotate(360deg); } }
@keyframes fadeInUp { from { opacity: 0; transform: translateY(20px); } to { opacity: 1; transform: translateY(0); } }
@keyframes fadeIn { from { opacity: 0; } to { opacity: 1; } }
@keyframes characterSlideUp { from { opacity: 0; transform: translateY(40px) scale(0.95); } to { opacity: 1; transform: translateY(0) scale(1); } }
.login-form-wrapper { animation: fadeInUp 0.6s ease-out; }
.login-header { animation: fadeInUp 0.6s ease-out 0.1s both; }
.form-field:nth-child(1) { animation: fadeInUp 0.5s ease-out 0.2s both; }
.form-field:nth-child(2) { animation: fadeInUp 0.5s ease-out 0.3s both; }
.form-field:nth-child(3) { animation: fadeInUp 0.5s ease-out 0.35s both; }
.form-options { animation: fadeInUp 0.5s ease-out 0.4s both; }
.btn-login { animation: fadeInUp 0.5s ease-out 0.5s both; }
.login-divider { animation: fadeIn 0.5s ease-out 0.6s both; }
.btn-social { animation: fadeInUp 0.5s ease-out 0.7s both; }
.login-signup { animation: fadeIn 0.5s ease-out 0.8s both; }
.characters-stage .character { animation: characterSlideUp 0.8s cubic-bezier(0.34, 1.56, 0.64, 1) both; }
.char-orange { animation-delay: 0.1s; }
.char-yellow { animation-delay: 0.2s; }
.char-black { animation-delay: 0.3s; }
.char-purple { animation-delay: 0.4s; }
.login-brand { animation: fadeIn 0.6s ease-out; }
.login-footer-links { animation: fadeIn 0.6s ease-out 0.5s both; }
.login-divider { display: flex; align-items: center; gap: 16px; margin: 4px 0; color: var(--text-tertiary); font-size: 13px; }
.login-divider::before, .login-divider::after { content: ''; flex: 1; height: 1px; background: var(--border-light); }
.btn-social { width: 100%; height: 48px; border: 1px solid var(--border-light); border-radius: var(--radius-sm); font-size: 14px; font-weight: 500; cursor: pointer; background: var(--bg-secondary); color: var(--text-primary); transition: var(--transition); display: flex; align-items: center; justify-content: center; gap: 10px; }
.btn-social:hover { background: var(--bg-tertiary); }
.login-signup { text-align: center; margin-top: 32px; font-size: 13px; color: var(--text-secondary); }
.login-signup a { color: var(--text-primary); text-decoration: none; font-weight: 600; }
.login-signup a:hover { text-decoration: underline; }
</style>
