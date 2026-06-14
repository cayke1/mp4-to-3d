import { render, screen, fireEvent } from "@testing-library/react";
import "@testing-library/jest-dom";
import { UploadZone } from "../UploadZone";

describe("UploadZone", () => {
  it("renderiza a zona de drop", () => {
    render(<UploadZone onFileSelected={jest.fn()} />);
    expect(screen.getByText(/arraste um vídeo/i)).toBeInTheDocument();
  });

  it("chama onFileSelected ao soltar um arquivo de vídeo", () => {
    const handler = jest.fn();
    render(<UploadZone onFileSelected={handler} />);
    const zone = screen.getByTestId("upload-zone");

    const file = new File(["content"], "tour.mp4", { type: "video/mp4" });
    fireEvent.drop(zone, {
      dataTransfer: { files: [file] },
    });

    expect(handler).toHaveBeenCalledWith(file);
  });

  it("não chama onFileSelected para arquivo não-vídeo", () => {
    const handler = jest.fn();
    render(<UploadZone onFileSelected={handler} />);
    const zone = screen.getByTestId("upload-zone");

    const file = new File(["content"], "doc.pdf", { type: "application/pdf" });
    fireEvent.drop(zone, {
      dataTransfer: { files: [file] },
    });

    expect(handler).not.toHaveBeenCalled();
  });

  it("fica desabilitado quando disabled=true", () => {
    render(<UploadZone onFileSelected={jest.fn()} disabled />);
    const zone = screen.getByTestId("upload-zone");
    expect(zone).toHaveClass("opacity-50");
  });
});
