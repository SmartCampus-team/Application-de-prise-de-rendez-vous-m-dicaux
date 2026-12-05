import { Outlet } from 'react-router'

import Footer from '../components/Footer.jsx'
import Header from '../components/Header.jsx'
import styles from './MainLayout.module.css'

// Gabarit commun : en-tête, contenu centré, pied de page.
export default function MainLayout() {
  return (
    <div className={styles.page}>
      <a href="#contenu" className={styles.lienEvitement}>
        Aller au contenu
      </a>
      <Header />
      <main id="contenu" className={styles.contenu}>
        <Outlet />
      </main>
      <Footer />
    </div>
  )
}
