import yaml
import os
import shutil
import datetime
import time

CONFIG_FILE = 'transferconfig.yml'

def load_config():
    if os.path.exists(CONFIG_FILE):
        with open(CONFIG_FILE, 'r') as f:
            return yaml.safe_load(f)
    return None

def save_config(config):
    with open(CONFIG_FILE, 'w') as f:
        yaml.dump(config, f)

def get_user_config():
    source_dir = input("Voer de bronmap in (bijv. C:\\bron): ")
    destination_dir = input("Voer de doelmap in (bijv. C:\\doel): ")
    start_time_str = input("Voer de starttijd voor overdracht in (HH:MM, bijv. 00:00): ")
    end_time_str = input("Voer de eindtijd voor overdracht in (HH:MM, bijv. 08:00): ")

    # Basic validation for time format
    try:
        datetime.datetime.strptime(start_time_str, '%H:%M')
        datetime.datetime.strptime(end_time_str, '%H:%M')
    except ValueError:
        print("Ongeldig tijdformaat. Gebruik HH:MM.")
        return get_user_config() # Recurse until valid input

    config = {
        'source_directory': source_dir,
        'destination_directory': destination_dir,
        'transfer_start_time': start_time_str,
        'transfer_end_time': end_time_str
    }
    save_config(config)
    return config

def is_transfer_time(start_time_str, end_time_str):
    now = datetime.datetime.now().time()
    start_time = datetime.datetime.strptime(start_time_str, '%H:%M').time()
    end_time = datetime.datetime.strptime(end_time_str, '%H:%M').time()

    if start_time <= end_time:
        return start_time <= now <= end_time
    else:  # Spans across midnight
        return now >= start_time or now <= end_time

def transfer_files(source_dir, destination_dir):
    if not os.path.exists(source_dir):
        print(f"Bronmap bestaat niet: {source_dir}")
        return
    if not os.path.exists(destination_dir):
        os.makedirs(destination_dir)
        print(f"Doelmap aangemaakt: {destination_dir}")

    print(f"Bestanden verplaatsen van '{source_dir}' naar '{destination_dir}'...")
    moved_count = 0
    for filename in os.listdir(source_dir):
        source_path = os.path.join(source_dir, filename)
        if os.path.isfile(source_path):
            try:
                # Get creation time of the file
                creation_timestamp = os.path.getctime(source_path)
                creation_date = datetime.datetime.fromtimestamp(creation_timestamp)
                year = creation_date.strftime('%Y')
                month = creation_date.strftime('%m')

                # Create year and month subdirectories
                year_dir = os.path.join(destination_dir, year)
                month_dir = os.path.join(year_dir, month)

                if not os.path.exists(year_dir):
                    os.makedirs(year_dir)
                    print(f"Jaarmap aangemaakt: {year_dir}")
                if not os.path.exists(month_dir):
                    os.makedirs(month_dir)
                    print(f"Maandmap aangemaakt: {month_dir}")

                final_destination_path = os.path.join(month_dir, filename)
                shutil.move(source_path, final_destination_path)
                print(f"Verplaatst: {filename} naar {os.path.join(year, month)}")
                moved_count += 1
            except Exception as e:
                print(f"Fout bij verplaatsen {filename}: {e}")
    print(f"Overdracht voltooid. {moved_count} bestanden verplaatst.")

def main():
    config = load_config()
    if not config:
        print("Configuratiebestand niet gevonden. Stel de configuratie in.")
        config = get_user_config()

    source_dir = config['source_directory']
    destination_dir = config['destination_directory']
    start_time_str = config['transfer_start_time']
    end_time_str = config['transfer_end_time']

    print(f"Bestandsoverdracht geconfigureerd: ")
    print(f"  Bron: {source_dir}")
    print(f"  Doel: {destination_dir}")
    print(f"  Tijdsvenster: {start_time_str} - {end_time_str}")

    while True:
        if is_transfer_time(start_time_str, end_time_str):
            print(f"[{datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] Binnen overdrachtstijdvenster. Start bestandsoverdracht.")
            transfer_files(source_dir, destination_dir)
        else:
            print(f"[{datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] Buiten overdrachtstijdvenster. Wachten...")
        time.sleep(60 * 5) # Check every 5 minutes

if __name__ == "__main__":
    main()