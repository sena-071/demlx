import { FileBadge2 } from 'lucide-react';

/**
 * A certificate: a sheet with a ribboned seal. Larger and more detailed than
 * the `certificate` entry in the icon map, which is the award medal — this is
 * the mark the path and the certificates panel end on. Inherits colour and
 * takes its size from the box it sits in.
 */
export function CertificateGlyph({ className }: { className?: string }) {
  return <FileBadge2 className={className} aria-hidden="true" focusable="false" />;
}
