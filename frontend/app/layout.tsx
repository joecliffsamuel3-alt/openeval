import './globals.css';
import type { ReactNode } from 'react';
export const metadata = { title: 'OpenEval', description: 'Open-source AI evaluation workspace' };
export default function RootLayout({ children }: { children: ReactNode }) { return <html lang="en"><body>{children}</body></html>; }
