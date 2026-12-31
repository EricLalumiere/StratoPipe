import { Suspense } from 'react'
import './globals.css'

export const metadata = {
  title: 'StratoPipe',
  description: 'Film Production Management Platform',
}

export default function RootLayout({
  children,
}: {
  children: React.ReactNode
}) {
  return (
    <html lang="en">
      <body><Suspense>{children}</Suspense></body>
    </html>
  )
}

