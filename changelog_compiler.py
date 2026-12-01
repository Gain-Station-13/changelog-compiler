import yaml
import argparse
import os
from datetime import datetime

def get_contributor_names() -> dict:
	filename = "contributors.csv"
	if not os.path.isfile(filename):
		return {}

	contributors: dict = {}

	with open(filename) as file:
		csv = file.readlines()
		for line in csv:
			values = line.split(",")
			if (len(values) > 1):
				contributors[values[0]] = "".join(values[1].rstrip('\n'))

	return contributors

def get_printed_name(author: str, print_names: bool) -> str:
	contributor_names: dict = get_contributor_names()

	printed_name = "all_authors"

	if print_names:
		printed_name = author
		if author in contributor_names:
			printed_name = contributor_names[author]

	return printed_name

def get_changes_list(author_changes: list) -> list:
	changes = list()
	change_dictionary: dict
	for change_dictionary in author_changes:
		change: str = list(change_dictionary.values())[0]
		changes.append(change)
		
	return changes

def valid_file(path):
	if not os.path.isfile(path):
		raise argparse.ArgumentTypeError(f"{path} is not a valid file")
	return path

def print_intro() -> str:
	month_text = datetime.today().strftime("%B %Y")

	return "# Changes in " + month_text + ":\n\n"

def read_yaml(print_dates: bool = False, 
				print_names: bool = False, 
				input_path: str = "./"):
		
	file = open(input_path, 'r')
	yaml_file = yaml.safe_load(file)
	file.close()
		
	changelog: dict = dict()

	for date in yaml_file:
		if print_dates:
			printed_date = date
		else:
			printed_date = "blank_date"
		
		if printed_date not in changelog:
			changelog[printed_date] = dict()

		for author in yaml_file[date]:
			printed_name = get_printed_name(author, print_names)
			
			if printed_name not in changelog[printed_date]:
				changelog[printed_date][printed_name] = list()

			changelog[printed_date][printed_name].extend(get_changes_list(yaml_file[date][author]))
		
	return changelog

def print_changelog(print_dates: bool = False, 
					print_names: bool = False, 
					input_path: str = "./", 
					output_file_name: str = "Changelog.txt"):

	output_file = open(output_file_name, 'w')

	changelog: dict = read_yaml(print_dates, print_names, input_path)
		
	output_file.write(print_intro())

	for date in changelog:
		if print_dates:
			output_file.write(date.strftime("%x") + ":\n")
		
		for author in changelog[date]:
			if print_names:
				output_file.write("## Changes by " + author + ":\n")
			
			for change in changelog[date][author]:
				output: str = "- " + change
				if not output.endswith("."):
					output += "."
				
				output += "\n"
				output_file.write(output)

	output_file.close()

def main():
	parser = argparse.ArgumentParser(
		prog="changelog_compiler.py",
		description="This program is meant to compile GS13 changelogs \
		into easily copy-able format for news/update announcements"
	)
	parser.add_argument("input_file", type=valid_file,
						help = "The path to the original .yml changelog file.")
	parser.add_argument("-d", "--print-dates", action="store_true", 
						help="Optional. Whether the changes should be sorted by date. Defaults to false.")
	parser.add_argument("-n", "--print-names", action="store_true",
						help="Optional. Whether the changes should be sorted by author. Defaults to false.")
	parser.add_argument("-o", "--output-file", default="Changelog.txt",
						help="Optional. The name of the output file. Can be a path to a folder too. Defaults to the current directory.")

	args = parser.parse_args()

	input_path: str = args.input_file
	print_dates: bool = args.print_dates
	print_names: bool = args.print_names
	output_file_name: str = args.output_file

	if not input_path.endswith(".yaml") and not input_path.endswith(".yml"):
		print("File is not in YAML/YML format!")
		return	

	print_changelog(print_dates, print_names, input_path, output_file_name)


if __name__ == "__main__":
	main()