import { ChangeEvent, FormEvent, RefObject } from "react";

type ChatComposerProps = {
  inputValue: string;
  isLoading: boolean;
  errorText: string | null;
  selectedFile: File | null;
  selectedFilePreviewUrl: string | null;
  fileInputRef: RefObject<HTMLInputElement | null>;
  onInputChange: (value: string) => void;
  onFileChange: (event: ChangeEvent<HTMLInputElement>) => void;
  onRemoveSelectedImage: () => void;
  onSubmit: (event: FormEvent<HTMLFormElement>) => void;
};

export function ChatComposer({
  inputValue,
  isLoading,
  errorText,
  selectedFile,
  selectedFilePreviewUrl,
  fileInputRef,
  onInputChange,
  onFileChange,
  onRemoveSelectedImage,
  onSubmit,
}: ChatComposerProps) {
  const isSubmitDisabled = isLoading || (!inputValue.trim() && !selectedFile);

  return (
    <form onSubmit={onSubmit} className="border-t border-slate-800 p-4">
      {errorText ? (
        <div className="mb-3 rounded-2xl border border-red-500/30 bg-red-500/10 px-4 py-3">
          <p className="text-xs font-semibold uppercase tracking-[0.16em] text-red-300">
            Request issue
          </p>
          <p className="mt-1 text-sm leading-6 text-red-100">{errorText}</p>
        </div>
      ) : null}

      {selectedFilePreviewUrl ? (
        <div className="mb-3 flex items-center justify-between gap-3 rounded-2xl border border-slate-800 bg-slate-950/50 p-3">
          <div className="flex min-w-0 items-center gap-3">
            <img
              src={selectedFilePreviewUrl}
              alt="Selected upload preview"
              className="h-16 w-16 rounded-xl border border-slate-800 object-cover"
            />
            <div className="min-w-0">
              <p className="truncate text-sm font-medium text-white">
                {selectedFile?.name ?? "Selected image"}
              </p>
              <p className="mt-1 text-xs leading-5 text-slate-400">
                Send with or without text. If you send only the image, the assistant will use
                visual catalog matching automatically.
              </p>
            </div>
          </div>

          <button
            type="button"
            onClick={onRemoveSelectedImage}
            className="shrink-0 rounded-2xl border border-slate-700 bg-slate-800 px-3 py-2 text-sm text-slate-200 transition hover:border-red-400 hover:text-white disabled:cursor-not-allowed disabled:opacity-60"
            disabled={isLoading}
          >
            Remove
          </button>
        </div>
      ) : null}

      <div className="mb-3 flex flex-wrap items-center gap-3">
        <label
          htmlFor="image-upload"
          className={`rounded-2xl border px-4 py-2 text-sm transition ${
            isLoading
              ? "cursor-not-allowed border-slate-800 bg-slate-900 text-slate-500"
              : "cursor-pointer border-slate-700 bg-slate-800 text-slate-200 hover:border-cyan-400"
          }`}
        >
          Upload image
        </label>

        <input
          ref={fileInputRef}
          id="image-upload"
          type="file"
          accept="image/png,image/jpeg,image/jpg"
          onChange={onFileChange}
          className="hidden"
          disabled={isLoading}
        />

        <span className="text-sm text-slate-400">
          {selectedFile?.name ?? "No image selected"}
        </span>

        {isLoading ? (
          <span className="rounded-full border border-cyan-500/20 bg-cyan-500/10 px-3 py-1 text-xs font-medium uppercase tracking-[0.14em] text-cyan-300">
            Checking catalog...
          </span>
        ) : null}
      </div>

      <div className="flex gap-3">
        <input
          type="text"
          value={inputValue}
          onChange={(event) => onInputChange(event.target.value)}
          placeholder="Ask for recommendations or describe what you need..."
          className="flex-1 rounded-2xl border border-slate-700 bg-slate-950 px-4 py-3 text-sm text-white outline-none placeholder:text-slate-500 focus:border-cyan-400 disabled:cursor-not-allowed disabled:opacity-60"
          disabled={isLoading}
        />
        <button
          type="submit"
          disabled={isSubmitDisabled}
          className="rounded-2xl bg-cyan-500 px-5 py-3 text-sm font-semibold text-slate-950 transition hover:bg-cyan-400 disabled:cursor-not-allowed disabled:opacity-60"
        >
          {isLoading ? "Sending..." : "Send"}
        </button>
      </div>

      <p className="mt-3 text-xs leading-5 text-slate-500">
        The assistant stays grounded to the local catalog and returns only catalog-backed products.
      </p>
    </form>
  );
}