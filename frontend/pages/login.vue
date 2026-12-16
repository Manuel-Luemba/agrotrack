<template>
  <div class="w-full max-w-md space-y-6">
    <!-- Brand -->
    <div class="text-center space-y-2">
      <div class="inline-flex items-center justify-center w-14 h-14 rounded-2xl bg-emerald-500 shadow-lg shadow-emerald-500/30">
        <UIcon name="i-heroicons-rectangle-group" class="w-8 h-8 text-white" />
      </div>
      <h1 class="text-3xl font-black tracking-tight uppercase">AgroTrack Angola</h1>
      <p class="text-xs font-bold uppercase tracking-widest text-emerald-400">
        Gestão Pecuária Offline-First & Cloud
      </p>
    </div>

    <!-- Card -->
    <div class="bg-gray-900/90 border border-gray-800 rounded-3xl p-6 sm:p-8 shadow-2xl space-y-6">
      <!-- Tabs -->
      <div class="grid grid-cols-2 gap-2 p-1 bg-gray-950 rounded-2xl">
        <button
          type="button"
          class="py-2.5 text-xs font-black uppercase tracking-wider rounded-xl transition-all"
          :class="mode === 'login' ? 'bg-emerald-500 text-white shadow' : 'text-gray-400 hover:text-white'"
          @click="mode = 'login'; errorMessage = ''"
        >
          Entrar
        </button>
        <button
          type="button"
          class="py-2.5 text-xs font-black uppercase tracking-wider rounded-xl transition-all"
          :class="mode === 'register' ? 'bg-emerald-500 text-white shadow' : 'text-gray-400 hover:text-white'"
          @click="mode = 'register'; errorMessage = ''"
        >
          Nova Fazenda
        </button>
      </div>

      <!-- Error alert -->
      <UAlert
        v-if="errorMessage"
        color="red"
        variant="soft"
        icon="i-heroicons-exclamation-triangle"
        :title="errorMessage"
      />

      <!-- Login Form -->
      <form v-if="mode === 'login'" class="space-y-4" @submit.prevent="handleLogin">
        <UFormGroup label="Email ou Utilizador" required>
          <UInput
            v-model="loginForm.username"
            placeholder="ex: gestor@fazenda.ao"
            icon="i-heroicons-user"
            size="lg"
            required
          />
        </UFormGroup>

        <UFormGroup label="Palavra-passe" required>
          <UInput
            v-model="loginForm.password"
            type="password"
            placeholder="••••••••"
            icon="i-heroicons-lock-closed"
            size="lg"
            required
          />
        </UFormGroup>

        <UButton
          type="submit"
          color="primary"
          size="lg"
          block
          :loading="isSubmitting"
          class="font-black uppercase tracking-wider rounded-xl mt-2"
        >
          Entrar na Fazenda
        </UButton>
      </form>

      <!-- Register Farm Form -->
      <form v-else class="space-y-3.5" @submit.prevent="handleRegister">
        <UFormGroup label="Nome da Fazenda" required>
          <UInput
            v-model="registerForm.farm_name"
            placeholder="Ex: Fazenda Boa Esperança"
            icon="i-heroicons-building-office-2"
            size="md"
            required
          />
        </UFormGroup>

        <div class="grid grid-cols-2 gap-3">
          <UFormGroup label="Província">
            <USelect
              v-model="registerForm.province"
              :options="provinces"
              size="md"
            />
          </UFormGroup>
          <UFormGroup label="Telefone">
            <UInput
              v-model="registerForm.phone"
              placeholder="+244 9XX XXX XXX"
              size="md"
            />
          </UFormGroup>
        </div>

        <UFormGroup label="Nome do Proprietário / Gestor" required>
          <UInput
            v-model="registerForm.owner_name"
            placeholder="Ex: Manuel Luemba"
            icon="i-heroicons-user-circle"
            size="md"
            required
          />
        </UFormGroup>

        <UFormGroup label="Email de Acesso" required>
          <UInput
            v-model="registerForm.email"
            type="email"
            placeholder="nome@fazenda.ao"
            icon="i-heroicons-envelope"
            size="md"
            required
          />
        </UFormGroup>

        <UFormGroup label="Palavra-passe (mín. 6 caracteres)" required>
          <UInput
            v-model="registerForm.password"
            type="password"
            placeholder="Crie uma palavra-passe segura"
            icon="i-heroicons-lock-closed"
            size="md"
            required
          />
        </UFormGroup>

        <UButton
          type="submit"
          color="primary"
          size="lg"
          block
          :loading="isSubmitting"
          class="font-black uppercase tracking-wider rounded-xl mt-2"
        >
          Criar Conta da Fazenda
        </UButton>
      </form>

      <!-- Offline fallback -->
      <div class="pt-4 border-t border-gray-800 text-center">
        <button
          type="button"
          class="text-xs font-semibold text-gray-400 hover:text-emerald-400 transition-colors"
          @click="continueOffline"
        >
          Sem rede agora? Continuar em Modo Offline Local →
        </button>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive } from 'vue'
import { useAuth } from '~/composables/useAuth'

definePageMeta({
  layout: 'auth',
})

const { login, registerFarm, enterOfflineMode } = useAuth()
const toast = useToast()

const mode = ref<'login' | 'register'>('login')
const isSubmitting = ref(false)
const errorMessage = ref('')

const provinces = [
  'Huíla',
  'Cunene',
  'Benguela',
  'Cuanza Sul',
  'Huambo',
  'Bié',
  'Malanje',
  'Luanda',
  'Bengo',
  'Namibe',
  'Cuando Cubango',
  'Moxico',
  'Uíge',
  'Zaire',
  'Lunda Norte',
  'Lunda Sul',
  'Cabinda',
  'Cuanza Norte',
]

const loginForm = reactive({
  username: '',
  password: '',
})

const registerForm = reactive({
  farm_name: '',
  province: 'Huíla',
  phone: '',
  owner_name: '',
  email: '',
  password: '',
})

const handleLogin = async () => {
  errorMessage.value = ''
  isSubmitting.value = true
  try {
    const res = await login(loginForm.username, loginForm.password)
    toast.add({
      title: `Bem-vindo, ${res.user.first_name || res.user.username}!`,
      description: `Conectado à ${res.tenant.name}.`,
      color: 'emerald',
    })
    await navigateTo('/')
  } catch (e: any) {
    errorMessage.value =
      e?.data?.detail ||
      'Não foi possível autenticar. Verifique a ligação ao servidor e as credenciais.'
  } finally {
    isSubmitting.value = false
  }
}

const handleRegister = async () => {
  errorMessage.value = ''
  isSubmitting.value = true
  try {
    const res = await registerFarm(registerForm)
    toast.add({
      title: 'Fazenda registada com sucesso!',
      description: `${res.tenant.name} está pronta a operar na nuvem e offline.`,
      color: 'emerald',
    })
    await navigateTo('/')
  } catch (e: any) {
    errorMessage.value =
      e?.data?.detail ||
      'Erro ao registar a fazenda. Verifique os dados ou a ligação ao servidor.'
  } finally {
    isSubmitting.value = false
  }
}

const continueOffline = async () => {
  enterOfflineMode()
  await navigateTo('/')
}
</script>
