"use client";

import { useCallback, useEffect, useState } from "react";
import Link from "next/link";
import { ClassesGrid } from "@/components/classes/ClassesGrid";
import { EnrollmentModal } from "@/components/classes/EnrollmentModal";
import { GridSkeleton } from "@/components/LoadingSkeleton";

type ClassItem = {
  id: number;
  name: string;
  description: string | null;
  created_at: string | null;
  created_by_id: number | null;
};

export default function ClassesPage() {
  const [classes, setClasses] = useState<ClassItem[]>([]);
  const [enrollmentClass, setEnrollmentClass] = useState<ClassItem | null>(null);
  const [loading, setLoading] = useState(true);

  const fetchClasses = useCallback(async () => {
    setLoading(true);
    const res = await fetch("/api/classes", { credentials: "include" });
    if (res.ok) {
      const data = await res.json();
      setClasses(data);
    }
    setLoading(false);
  }, []);

  useEffect(() => {
    fetchClasses();
  }, [fetchClasses]);

  return (
    <div>
      <h1 className="text-3xl font-bold tracking-tight text-white">
        Classes
      </h1>
      <p className="mt-2 text-slate-400">
        Create classes and enroll students. Open enrollment to add students.
      </p>

      {loading ? (
        <div className="mt-6">
          <GridSkeleton count={6} />
        </div>
      ) : (
        <ClassesGrid
          classes={classes}
          onEnrollClick={setEnrollmentClass}
          onUpdated={fetchClasses}
        />
      )}

      {enrollmentClass && (
        <EnrollmentModal
          classItem={enrollmentClass}
          onClose={() => setEnrollmentClass(null)}
          onEnrolled={fetchClasses}
        />
      )}

      <p className="mt-6 text-sm text-slate-500">
        <Link href="/dashboard" className="text-brand-400 hover:text-brand-300 transition-colors">Back to dashboard</Link>
      </p>
    </div>
  );
}
