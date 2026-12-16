from django.core.management.base import BaseCommand
from apps.animals.models import Species, Breed

class Command(BaseCommand):
    help = 'Povoa a base de dados com espécies e raças iniciais'

    def handle(self, *args, **options):
        data = {
            'Bovino': ['Angus', 'Nelore', 'Brahman', 'Gir', 'Holandesa', 'Jersey'],
            'Suíno': ['Landrace', 'Large White', 'Duroc', 'Pietrain'],
            'Ovino': ['Santa Inês', 'Dorper', 'Texel'],
            'Caprino': ['Boer', 'Anglo-Nubiana'],
            'Avícola': ['Cobb', 'Ross', 'Isa Brown'],
            'Equino': ['Lusitano', 'Quarto de Milha', 'Árabe']
        }

        for species_name, breeds in data.items():
            species, created = Species.objects.get_or_create(name=species_name)
            if created:
                self.stdout.write(self.style.SUCCESS(f'Espécie criada: {species_name}'))
            
            for breed_name in breeds:
                breed, b_created = Breed.objects.get_or_create(species=species, name=breed_name)
                if b_created:
                    self.stdout.write(f'  - Raça criada: {breed_name}')

        self.stdout.write(self.style.SUCCESS('Catálogo base povoado com sucesso!'))
