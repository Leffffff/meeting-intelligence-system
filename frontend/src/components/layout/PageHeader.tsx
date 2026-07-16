interface PageHeaderProps {
  title: string;
  description?: string;
}

/** Consistent page title + subtitle block used at the top of every page. */
export function PageHeader({ title, description }: PageHeaderProps) {
  return (
    <header className="mb-8 space-y-1">
      <h1 className="text-2xl font-semibold tracking-tight">{title}</h1>
      {description ? (
        <p className="text-sm text-muted-foreground">{description}</p>
      ) : null}
    </header>
  );
}
