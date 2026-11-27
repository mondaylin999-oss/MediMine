"use client";
import SourceList from "@/components/SourceList";
import { PageHeader } from "@/components/ui";
import { useI18n } from "@/lib/i18n";

export default function Sources() {
  const { t } = useI18n();
  return (<><PageHeader title={t.common.sources} sub="Reference organisations used to build MediMind's knowledge base. Listing a source does not imply endorsement of MediMind." /><SourceList /></>);
}
