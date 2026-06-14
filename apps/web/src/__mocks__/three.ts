// Mock mínimo de Three.js para testes Jest (jsdom não tem WebGL)
export const Vector3 = jest.fn().mockImplementation((x = 0, y = 0, z = 0) => ({ x, y, z, copy: jest.fn(), set: jest.fn() }));
export const Color = jest.fn();
export const MeshStandardMaterial = jest.fn();
export const BoxGeometry = jest.fn();
export const Mesh = jest.fn();
