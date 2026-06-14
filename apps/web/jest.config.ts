import type { Config } from "jest";

const config: Config = {
  testEnvironment: "jsdom",
  setupFilesAfterEnv: ["@testing-library/jest-dom"],
  moduleNameMapper: {
    "^@/(.*)$": "<rootDir>/src/$1",
    // Three.js e módulos ES
    "^three$": "<rootDir>/src/__mocks__/three.ts",
    "^@react-three/(.*)$": "<rootDir>/src/__mocks__/@react-three/$1.ts",
  },
  transform: {
    "^.+\\.(ts|tsx)$": ["ts-jest", { tsconfig: { jsx: "react-jsx" } }],
  },
  testMatch: ["**/__tests__/**/*.test.(ts|tsx)"],
};

export default config;
