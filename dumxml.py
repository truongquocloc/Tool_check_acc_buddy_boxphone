
import uiautomator2 as u2



d = u2.connect("ce031713d412a73602")

xml = d.dump_hierarchy(compressed=False, pretty=False, max_depth=100)
with open("log.xml", 'w', encoding='utf-8') as file:
  file.write(xml)

