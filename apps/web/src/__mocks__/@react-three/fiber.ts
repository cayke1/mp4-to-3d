export const Canvas = ({ children }: { children: React.ReactNode }) => children;
export const useThree = () => ({
  camera: { position: { copy: jest.fn(), set: jest.fn() } },
  controls: { target: { copy: jest.fn() }, update: jest.fn() },
});
export const useFrame = jest.fn();
