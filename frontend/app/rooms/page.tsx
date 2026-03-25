import Link from "next/link";
export default function RoomsPage() {
  return (
    <div className="flex">
      <aside className="hidden md:flex flex-col h-[calc(100vh-64px)] w-64 fixed left-0 top-16 bg-surface p-4 space-y-2 text-sm font-medium shadow-2xl">
        <div className="mb-8 px-2">
          <h2 className="font-headline text-2xl font-bold text-primary">Avito.tech</h2>
          <p className="text-xs text-slate-500 font-normal">Переговорки</p>
        </div>
        <nav className="flex flex-col gap-1">
          <Link className="flex items-center gap-3 px-4 py-3 bg-primary/10 text-primary rounded-xl font-bold" href="/rooms">
            <span className="material-symbols-outlined">meeting_room</span>
            <span>Переговорки</span>
          </Link>
        </nav>
      </aside>

      <main className="flex-1 md:ml-64 p-6 md:p-10 min-h-screen pt-20 bg-surface">
        <div className="max-w-6xl mx-auto space-y-10">
          <section className="flex flex-col md:flex-row md:items-end justify-between gap-6">
            <div className="space-y-2">
              <h1 className="text-4xl md:text-5xl font-black font-headline tracking-tighter text-on-surface">Доступные переговорки</h1>
              <p className="text-on-surface-variant max-w-lg">Найдите идеальное пространство для командной работы или важного звонка.</p>
            </div>
          </section>

          <section className="font-body grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-8">
            <div className="group relative bg-surface-container-lowest rounded-[2rem] overflow-hidden transition-all duration-500 hover:shadow-2xl hover:shadow-primary/10">
              <div className="aspect-[4/3] overflow-hidden relative">
                {/* eslint-disable-next-line @next/next/no-img-element */}
                <img
                  className="w-full h-full object-cover transition-transform duration-700 group-hover:scale-110"
                  src="https://images.unsplash.com/photo-1497366216548-37526070297c?auto=format&fit=crop&q=80&w=600&h=450"
                  alt="Room"
                />
              </div>
              <div className="p-6 space-y-4">
                <div className="flex justify-between items-start">
                  <div>
                    <h3 className="text-xl font-bold font-headline text-on-surface">Питер</h3>
                    <p className="text-on-surface-variant text-sm flex items-center gap-1">Этаж 4, Центарль</p>
                  </div>
                  <span className="bg-surface-container text-on-surface-variant px-3 py-1 rounded-lg text-xs font-bold">4-6 чел.</span>
                </div>
                <button className="w-full py-4 rounded-xl bg-primary text-white font-bold transition-all hover:bg-primary/90 scale-98">Забронировать</button>
              </div>
            </div>
          </section>
        </div>
      </main>
    </div>
  );
}
