import styles from './Logo.module.css'

export default function Logo() {
  return (
    <span className={styles.logo}>
      <svg className={styles.symbole} viewBox="0 0 36 36" aria-hidden="true">
        <rect width="36" height="36" rx="10" fill="currentColor" />
        <path d="M18 10v16M10 18h16" stroke="#fff" strokeWidth="4" strokeLinecap="round" />
      </svg>
      <span className={styles.nom}>Atlas Santé</span>
    </span>
  )
}
