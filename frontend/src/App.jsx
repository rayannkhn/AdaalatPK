import { Routes, Route } from 'react-router-dom'
import Layout from './components/Layout'
import Home from './pages/Home'
import CaseList from './pages/CaseList'
import CaseDetail from './pages/CaseDetail'
import Politicians from './pages/Politicians'
import PoliticianDetail from './pages/PoliticianDetail'
import RTIPage from './pages/RTIPage'

export default function App() {
  return (
    <Routes>
      <Route element={<Layout />}>
        <Route path="/" element={<Home />} />
        <Route path="/cases" element={<CaseList />} />
        <Route path="/cases/:id" element={<CaseDetail />} />
        <Route path="/politicians" element={<Politicians />} />
        <Route path="/politicians/:id" element={<PoliticianDetail />} />
        <Route path="/rti/:caseId" element={<RTIPage />} />
      </Route>
    </Routes>
  )
}
