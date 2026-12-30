import type { Metadata } from "next";
import "./style.css";

export const metadata: Metadata = {
  title: "SquadFinder · Zespoły studenckie",
  description: "Znajdź zespół na studiach według technologii, roli i wspólnych terminów.",
};

export default function Layout({ children }: { children: React.ReactNode }) {
  return <html lang="pl"><body>{children}</body></html>;
}
