import sqlite3

def seed_data():
    conn = sqlite3.connect('monkoin.db')
    cursor = conn.cursor()
    
    cursor.execute("DELETE FROM items")
    
    items = [
        ('Plombier', 'service', 10000, 4.8, 'Disponible', 'images/serv-plombier.jpg'),
        ('Électricien', 'service', 12000, 4.7, 'Disponible', 'images/serv-electricien.jpg'),
        ('Mécanicien', 'service', 15000, 4.6, 'Occupé', 'images/serv-mecanicien.jpg'),
        ('Livraison', 'service', 2000, 4.9, 'Disponible', 'images/serv-livraison.jpg'),
        ('Tomate', 'produit', 500, 4.5, 'Frais', 'images/prod-tomate.jpg'),
        ('Oignon', 'produit', 400, 4.4, 'Disponible', 'images/prod-oignon.jpg'),
        ('Poisson Rouge', 'produit', 2500, 4.8, 'Frais', 'images/prod-poisson.jpg'),
        ('Piment Vert Frais', 'produit', 1000, 4.7, 'Disponible', 'images/prod-piment.jpg')
    ]
    
    cursor.executemany(
        "INSERT INTO items (title, category, price, rating, status, image_url) VALUES (?, ?, ?, ?, ?, ?)",
        items
    )
    
    conn.commit()
    conn.close()

if __name__ == '__main__':
    seed_data()