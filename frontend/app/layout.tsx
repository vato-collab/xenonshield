import './globals.css'
import type { Metadata } from 'next'
import { Space_Grotesk, Orbitron } from 'next/font/google'

const spaceGrotesk = Space_Grotesk({ subsets: ['latin'], variable: '--font-space' })
const orbitron = Orbitron({ subsets: ['latin'], variable: '--font-orbit' })

export const metadata: Metadata = {
  title: 'XenonShield Ops Console',
  description: 'Alien-grade fraud anomaly detection platform'
}

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en">
      <body className={`${spaceGrotesk.variable} ${orbitron.variable} bg-alien-grid min-h-screen`}>
        <div className="scanline min-h-screen">
          {children}
        </div>
      </body>
    </html>
  )
}
