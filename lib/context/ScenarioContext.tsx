"use client";
import { createContext, useContext, useEffect, useState, type ReactNode } from "react";

const DEFAULT_SCENARIO = "boutique";
const STORAGE_KEY = "alpha_scenario";

interface ScenarioCtx {
  scenario: string;
  setScenario: (s: string) => void;
}

const Ctx = createContext<ScenarioCtx>({ scenario: DEFAULT_SCENARIO, setScenario: () => {} });

export function ScenarioProvider({ children }: { children: ReactNode }) {
  const [scenario, setScenarioState] = useState(DEFAULT_SCENARIO);

  useEffect(() => {
    const stored = localStorage.getItem(STORAGE_KEY);
    if (stored) setScenarioState(stored);
  }, []);

  function setScenario(s: string) {
    setScenarioState(s);
    localStorage.setItem(STORAGE_KEY, s);
  }

  return <Ctx.Provider value={{ scenario, setScenario }}>{children}</Ctx.Provider>;
}

export function useScenario() {
  return useContext(Ctx);
}
