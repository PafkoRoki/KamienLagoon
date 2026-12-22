import Home from './pages/Home'
import AppLoader from './components/AppLoader'
import LanguageProvider from './components/LanguageProvider'

export default function App() {
  return (
    <LanguageProvider>
      <AppLoader />
      <Home />
    </LanguageProvider>
  )
}