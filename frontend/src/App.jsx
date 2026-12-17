import { Route, Routes } from 'react-router'
import Layout from './components/Layout.jsx'
import AboutPage from './pages/AboutPage.jsx'
import AnalysisPage from './pages/AnalysisPage.jsx'
import CompaniesPage from './pages/CompaniesPage.jsx'
import CompanyPage from './pages/CompanyPage.jsx'
import NewsPage from './pages/NewsPage.jsx'
import NotFoundPage from './pages/NotFoundPage.jsx'

// Which page to show for each address. Every page is shown inside
// <Layout>, which adds the header and the footer.
export default function App() {
  return (
    <Routes>
      <Route element={<Layout />}>
        <Route index element={<CompaniesPage />} />
        <Route path="companies/:ticker" element={<CompanyPage />} />
        <Route path="companies/:ticker/analysis" element={<AnalysisPage />} />
        <Route path="news" element={<NewsPage />} />
        <Route path="about" element={<AboutPage />} />
        <Route path="*" element={<NotFoundPage />} />
      </Route>
    </Routes>
  )
}
