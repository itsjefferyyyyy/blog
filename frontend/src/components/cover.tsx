import Image from "next/image";

interface CoverProps {
  src: string;
  alt?: string;
  sizes: string;
  className?: string;
  preload?: boolean;
}

/** Fills its (positioned) parent. Pictures from other sites skip the optimizer. */
export function Cover({ src, alt = "", sizes, className, preload }: CoverProps) {
  return (
    <Image
      src={src}
      alt={alt}
      fill
      sizes={sizes}
      preload={preload}
      unoptimized={!src.startsWith("/covers/")}
      className={className}
      style={{ objectFit: "cover" }}
    />
  );
}
