import { ref, computed } from 'vue'

const currentLanguage = ref('PT')

const dictionaries: Record<string, Record<string, string>> = {
  PT: {
    dashboard: 'Dashboard',
    animals: 'Gestão de Animais',
    health: 'Sanidade Animal',
    weighing: 'Controlo de Pesagens',
    reproduction: 'Reprodução',
    locations: 'Gestão de Pastos',
    finance: 'Finanças',
    settings: 'Configurações'
  },
  UMBUNDO: {
    dashboard: 'Ondjango (Dashboard)',
    animals: 'Oku tata Ovinyama',
    health: 'Uhayele Wovinyama',
    weighing: 'Okupesa',
    reproduction: 'Okucita',
    locations: 'Ovindila Vioku Fela',
    finance: 'Olombongo',
    settings: 'Oku Sokiyiwa'
  },
  NYANEKA: {
    dashboard: 'Ondyango',
    animals: 'Outati Wovipuka',
    health: 'Ekongoko',
    weighing: 'Ovipeha',
    reproduction: 'Okutyita',
    locations: 'Omapambo',
    finance: 'Onombongo',
    settings: 'Omapangiyo'
  }
}

export const useTranslations = () => {
  const setLanguage = (lang: string) => {
    if (dictionaries[lang]) {
      currentLanguage.value = lang
    }
  }

  const t = (key: string) => {
    return dictionaries[currentLanguage.value][key] || key
  }

  return {
    currentLanguage,
    setLanguage,
    t
  }
}
