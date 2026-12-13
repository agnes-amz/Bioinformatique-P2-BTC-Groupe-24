import os
import shutil
import math
from random import randint
import matplotlib.pyplot as plt


###############################################################################


# All new folders are built from the folder containing our script
# We found the os and shutil modules online
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
INPUT_DIR = os.path.join(SCRIPT_DIR, "input")
OUTPUT_DIR = os.path.join(SCRIPT_DIR, "output")
IMAGES_DIR = os.path.join(SCRIPT_DIR, "images")

DATA_FILENAME = "data_real.csv"
SOURCE_FILE = os.path.join(SCRIPT_DIR, DATA_FILENAME)
INPUT_FILE = os.path.join(INPUT_DIR, DATA_FILENAME)


# Function no.1
# Create the new folders and copy data_real.csv into the input folder

def prepare_folders():
    for folder in (INPUT_DIR, OUTPUT_DIR, IMAGES_DIR):
        os.makedirs(folder, exist_ok=True)

    # If the source file is absent, the copy already in 'input' is used
    if os.path.exists(SOURCE_FILE):
        shutil.copy(SOURCE_FILE, INPUT_FILE)


# Function no. 2
# Its parameters are : the path of the CSV file in the computer
# And the site where the samples have been collected : ileum, caecum or colon

def read_values(filepath, site_name):
    
    # A dictionary for each treatment
    # In the dictionary, each day is a key, each log10 is a value
    # We have seen this method online
    # The useful rows are : mouse_id, treatment, experimental_day, sample_site and counts_live_bacteria_per_wet_g
    # In the new CSV, there will be : mouse_id, treatment, experimental_day
    
    anti = {}
    placebo = {}
    rows = []

    f = open(filepath, 'r')

    # Ignore the header line
    f.readline()

    # Get the first data line and remove the invisible \n
    line = f.readline().replace('\n', '')

    while line != '':
        data = line.split(';')

        mouse_id = data[1]
        treatment = data[2]
        experimental_day = int(data[5])
        sample_site = data[8]
        counts_live_bacteria = math.log10(float(data[9]))

        if sample_site == site_name:
            if treatment == "Antibiotic":
                dictionary = anti
            else:  # The treatment is a placebo
                dictionary = placebo

            # Create the list for this day if it does not exist yet
            if experimental_day not in dictionary:
                dictionary[experimental_day] = []
            dictionary[experimental_day].append(counts_live_bacteria)

            rows.append([mouse_id, treatment, experimental_day, counts_live_bacteria])

        # Get the next data line and remove the invisible \n
        line = f.readline().replace('\n', '')

    f.close()
    return anti, placebo, rows


# Function no. 3
# Write the new CSV files with a header and the rows
# And put it in the 'output' folder

def write_csv(filename, header, rows):
    f = open(os.path.join(OUTPUT_DIR, filename), 'w')
    f.write(';'.join(header) + '\n')

    for row in rows:
        f.write(';'.join(str(value) for value in row) + '\n')

    f.close()


# Function no. 4
# Return the sorted days with the min, max and mean value of each day

def compute_stats(values_by_day):
    days = sorted(values_by_day.keys())
    y_min = []
    y_max = []
    y_mean = []

    for day in days:
        values = values_by_day[day]
        y_min.append(min(values))
        y_max.append(max(values))
        y_mean.append(sum(values) / len(values))

    return days, y_min, y_max, y_mean


# Function no. 5
# Return the area graph of the fecal samples

def draw_graph(anti, placebo):
    figure, axes = plt.subplots()

    # '_a' means antibiotic, '_p' means placebo
    days_a, min_a, max_a, mean_a = compute_stats(anti)
    days_p, min_p, max_p, mean_p = compute_stats(placebo)

    # Colors
    axes.plot(days_a, min_a, color='red', alpha=0.25)
    axes.plot(days_a, max_a, color='red', alpha=0.25)
    axes.plot(days_a, mean_a, linestyle='--', color='grey', alpha=0.25)
    axes.fill_between(days_a, min_a, max_a, color='red', alpha=0.15, label='Antibiotic')

    axes.plot(days_p, min_p, color='blue', alpha=0.25)
    axes.plot(days_p, max_p, color='blue', alpha=0.25)
    axes.plot(days_p, mean_p, linestyle='--', color='grey', alpha=0.25)
    axes.fill_between(days_p, min_p, max_p, color='blue', alpha=0.15, label='Placebo')

    # Labeling
    axes.set_title("Fecal live bacteria")
    axes.set_xlabel("Washout day")
    axes.set_ylabel("log10(live bacteria/wet g)")
    axes.grid(True, linestyle='--', color='grey')
    axes.legend()
    
    # Saving the graph in the 'images' folder and showing it in the interpreter
    figure.savefig(os.path.join(IMAGES_DIR, "fecal.png"), dpi=300)
    plt.show()


# Function no. 6
# Return the box plot of the ileal and cecal samples

def draw_boxplot(anti, placebo, site_name):
    # Since it's a boxplot, there's no separation depending on the day
    # All the values are together in a list
    
    y_anti = []
    for day in anti:
        y_anti = y_anti + anti[day]

    y_placebo = []
    for day in placebo:
        y_placebo = y_placebo + placebo[day]

    figure, axes = plt.subplots()

    # Placebo box at position 1, antibiotic box at position 2
    axes.boxplot([y_placebo, y_anti], showfliers=False)

    # Shift the dots randomly on the horizontal axis to limit overlapping
    x_placebo = [randint(90, 110) / 100 for v in y_placebo]
    x_anti = [randint(190, 210) / 100 for v in y_anti]
    
    # Colors
    axes.plot(x_placebo, y_placebo, linestyle='None', marker='o', color='blue', alpha=0.25, label='Placebo')
    axes.plot(x_anti, y_anti, linestyle='None', marker='o', color='red', alpha=0.25, label='ABX')

    # Labeling
    axes.set_title(site_name + " live bacteria")
    axes.set_xlabel("Treatment")
    axes.set_ylabel("log10(live bacteria/wet g)")
    axes.set_xticks([1, 2])
    axes.set_xticklabels(["", ""])
    axes.grid(True, linestyle='--', color='grey')
    axes.legend()

    # Saving the graph in the 'images' folder and showing it in the interpreter
    figure.savefig(os.path.join(IMAGES_DIR, site_name.lower() + ".png"), dpi=300)
    plt.show()


###############################################################################


# Main code

prepare_folders()

# Fecal samples : CSV file and area graph
anti, placebo, rows = read_values(INPUT_FILE, "Colon")
write_csv("fecal.csv", ["mouse_id", "treatment", "experimental_day", "counts_live_bacteria"], rows)
draw_graph(anti, placebo)

# Ileum and caecum samples : CSV files and box plots
for site, name in (("Ileum", "Ileal"), ("Caecum", "Cecal")):
    anti, placebo, rows = read_values(INPUT_FILE, site)
    box_rows = [[row[1], row[3]] for row in rows]  # Keep treatment and count only
    write_csv(name.lower() + ".csv", ["treatment", "counts_live_bacteria"], box_rows)
    draw_boxplot(anti, placebo, name)