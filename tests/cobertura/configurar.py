"""Crea phpunit.cobertura.xml: el phpunit.xml.dist con la cobertura sobre todo app/ (sin vistas, configuración,
migraciones ni semillas), el mismo alcance de las mediciones del 18/11, 19/11 y 23/11 (K04)."""
s = open('phpunit.xml.dist', encoding='utf-8').read()
dirs = ['Libraries', 'Services', 'Controllers', 'Filters', 'Adapters', 'Commands', 'Helpers', 'Database/SQLSRV']
inc = ''.join(f'<directory suffix=".php">./app/{d}</directory>' for d in dirs)
viejo = '<directory suffix=".php">./app/Libraries/Finanzas</directory>'
assert viejo in s, 'phpunit.xml.dist cambió: revisar el alcance de la cobertura'
open('phpunit.cobertura.xml', 'w', encoding='utf-8').write(s.replace(viejo, inc))
print('Cobertura sobre', ', '.join(dirs))
