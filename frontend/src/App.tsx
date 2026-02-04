import { Routes, Route } from 'react-router-dom'
import Layout from './components/common/Layout'
import ConsolePage from './components/Console/ConsolePage'
import ArchivePage from './components/Archive/ArchivePage'
import VaultPage from './components/Vault/VaultPage'

function App() {
  return (
    <Routes>
      <Route path="/" element={<Layout />}>
        <Route index element={<ConsolePage />} />
        <Route path="console" element={<ConsolePage />} />
        <Route path="archive" element={<ArchivePage />} />
        <Route path="vault/:briefId" element={<VaultPage />} />
      </Route>
    </Routes>
  )
}

export default App
