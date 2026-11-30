// Hierarchical location data: State → District → Courts & Police Stations
// This enables cascading dropdowns: State → District → Court/Police Station

export const STATE_DISTRICT_DATA = [
  {
    state: "Andhra Pradesh",
    districts: [
      {
        district: "Visakhapatnam",
        courts: ["Visakhapatnam District Court, Visakhapatnam"],
        policeStations: ["Visakhapatnam Central, Visakhapatnam", "Dwaraka Nagar, Visakhapatnam", "Gajuwaka, Visakhapatnam", "Pendurthi, Visakhapatnam"]
      },
      {
        district: "Vijayawada",
        courts: ["Vijayawada District Court, Vijayawada"],
        policeStations: ["Vijayawada Central, Vijayawada", "Governorpet, Vijayawada", "Nunna, Vijayawada", "Patamata, Vijayawada"]
      },
      {
        district: "Guntur",
        courts: ["Guntur District Court, Guntur"],
        policeStations: ["Guntur Urban, Guntur", "Guntur Rural, Guntur", "Tenali, Guntur", "Narasaraopet, Guntur"]
      },
      {
        district: "Nellore",
        courts: ["Nellore District Court, Nellore"],
        policeStations: ["Nellore Urban, Nellore", "Nellore Rural, Nellore", "Kavali, Nellore", "Gudur, Nellore"]
      },
      {
        district: "Kurnool",
        courts: ["Kurnool District Court, Kurnool"],
        policeStations: ["Kurnool Urban, Kurnool", "Kurnool Rural, Kurnool", "Adoni, Kurnool", "Nandyal, Kurnool"]
      },
      {
        district: "Rajahmundry",
        courts: ["Rajahmundry District Court, Rajahmundry"],
        policeStations: ["Rajahmundry Urban, Rajahmundry", "Rajahmundry Rural, Rajahmundry", "Kakinada, Rajahmundry"]
      },
      {
        district: "Tirupati",
        courts: ["Tirupati District Court, Tirupati"],
        policeStations: ["Tirupati Urban, Tirupati", "Tirupati Rural, Tirupati", "Chittoor, Tirupati", "Madanapalle, Tirupati"]
      }
    ]
  },
  {
    state: "Arunachal Pradesh",
    districts: [
      {
        district: "Itanagar",
        courts: ["Itanagar District Court, Itanagar", "Gauhati High Court (Itanagar Bench), Itanagar"],
        policeStations: ["Itanagar, Itanagar", "Naharlagun, Itanagar", "Banderdewa, Itanagar"]
      }
    ]
  },
  {
    state: "Assam",
    districts: [
      {
        district: "Guwahati",
        courts: ["Guwahati District Court, Guwahati", "Gauhati High Court, Guwahati"],
        policeStations: ["Guwahati Central, Guwahati", "Paltan Bazar, Guwahati", "Dispur, Guwahati", "Chandmari, Guwahati", "Geetanagar, Guwahati", "Basistha, Guwahati"]
      },
      {
        district: "Silchar",
        courts: ["Silchar District Court, Silchar"],
        policeStations: ["Silchar, Silchar", "Hailakandi, Silchar", "Karimganj, Silchar"]
      },
      {
        district: "Dibrugarh",
        courts: ["Dibrugarh District Court, Dibrugarh"],
        policeStations: ["Dibrugarh, Dibrugarh", "Tinsukia, Dibrugarh", "Sivasagar, Dibrugarh"]
      },
      {
        district: "Jorhat",
        courts: ["Jorhat District Court, Jorhat"],
        policeStations: ["Jorhat, Jorhat", "Golaghat, Jorhat", "Majuli, Jorhat"]
      },
      {
        district: "Tezpur",
        courts: ["Tezpur District Court, Tezpur"],
        policeStations: ["Tezpur, Tezpur", "Sonitpur, Tezpur", "Biswanath Chariali, Tezpur"]
      }
    ]
  },
  {
    state: "Bihar",
    districts: [
      {
        district: "Patna",
        courts: ["Patna District Court, Patna", "Patna High Court, Patna"],
        policeStations: ["Boring Road, Patna", "Kankarbagh, Patna", "Gandhi Maidan, Patna", "Kotwali, Patna", "Danapur, Patna", "Phulwari Sharif, Patna", "Patna City, Patna", "Kadam Kuan, Patna"]
      },
      {
        district: "Gaya",
        courts: ["Gaya District Court, Gaya"],
        policeStations: ["Gaya, Gaya", "Bodh Gaya, Gaya", "Sherghati, Gaya", "Tekari, Gaya"]
      },
      {
        district: "Bhagalpur",
        courts: ["Bhagalpur District Court, Bhagalpur"],
        policeStations: ["Bhagalpur, Bhagalpur", "Naugachia, Bhagalpur", "Kahalgaon, Bhagalpur"]
      },
      {
        district: "Muzaffarpur",
        courts: ["Muzaffarpur District Court, Muzaffarpur"],
        policeStations: ["Muzaffarpur, Muzaffarpur", "Sitamarhi, Muzaffarpur", "Vaishali, Muzaffarpur"]
      },
      {
        district: "Darbhanga",
        courts: ["Darbhanga District Court, Darbhanga"],
        policeStations: ["Darbhanga, Darbhanga", "Madhubani, Darbhanga", "Samastipur, Darbhanga"]
      },
      {
        district: "Purnia",
        courts: ["Purnia District Court, Purnia"],
        policeStations: ["Purnia, Purnia", "Katihar, Purnia", "Araria, Purnia"]
      }
    ]
  },
  {
    state: "Chandigarh",
    districts: [
      {
        district: "Chandigarh",
        courts: ["Chandigarh District Court, Chandigarh", "Punjab & Haryana High Court, Chandigarh"],
        policeStations: ["Sector 17, Chandigarh", "Sector 26, Chandigarh", "Sector 34, Chandigarh", "Sector 11, Chandigarh", "Sector 31, Chandigarh", "Manimajra, Chandigarh"]
      }
    ]
  },
  {
    state: "Chhattisgarh",
    districts: [
      {
        district: "Raipur",
        courts: ["Raipur District Court, Raipur", "Chhattisgarh High Court, Bilaspur"],
        policeStations: ["Raipur Central, Raipur", "Civil Lines, Raipur", "Deo Nagar, Raipur", "Telaibandha, Raipur", "Gudhiyari, Raipur", "Amanaka, Raipur"]
      },
      {
        district: "Bilaspur",
        courts: ["Bilaspur District Court, Bilaspur", "Chhattisgarh High Court, Bilaspur"],
        policeStations: ["Bilaspur, Bilaspur", "Mungeli, Bilaspur", "Janjgir-Champa, Bilaspur"]
      },
      {
        district: "Durg",
        courts: ["Durg District Court, Durg"],
        policeStations: ["Durg, Durg", "Bhilai, Durg", "Rajnandgaon, Durg", "Balod, Durg"]
      },
      {
        district: "Korba",
        courts: ["Korba District Court, Korba"],
        policeStations: ["Korba, Korba", "Korba Rural, Korba", "Surajpur, Korba"]
      }
    ]
  },
  {
    state: "Delhi",
    districts: [
      {
        district: "Central Delhi",
        courts: ["Patiala House District Court, Delhi", "Tis Hazari District Court, Delhi"],
        policeStations: ["Connaught Place, Delhi", "Karol Bagh, Delhi", "Civil Lines, Delhi", "Paharganj, Delhi", "Daryaganj, Delhi", "Kotwali, Delhi"]
      },
      {
        district: "New Delhi",
        courts: ["Saket District Court, Delhi"],
        policeStations: ["Chanakyapuri, Delhi", "Vasant Vihar, Delhi", "RK Puram, Delhi", "Hauz Khas, Delhi", "Sarojini Nagar, Delhi", "Defence Colony, Delhi"]
      },
      {
        district: "North Delhi",
        courts: ["Rohini District Court, Delhi"],
        policeStations: ["Rohini, Delhi", "Shalimar Bagh, Delhi", "Model Town, Delhi", "Ashok Vihar, Delhi", "Keshav Puram, Delhi"]
      },
      {
        district: "South Delhi",
        courts: ["Saket District Court, Delhi"],
        policeStations: ["Saket, Delhi", "Lajpat Nagar, Delhi", "Hauz Khas, Delhi", "Vasant Kunj, Delhi", "Mehrauli, Delhi", "Kalkaji, Delhi"]
      },
      {
        district: "East Delhi",
        courts: ["Karkardooma District Court, Delhi"],
        policeStations: ["Preet Vihar, Delhi", "Laxmi Nagar, Delhi", "Mayur Vihar, Delhi", "Shahdara, Delhi", "Gandhi Nagar, Delhi"]
      },
      {
        district: "West Delhi",
        courts: ["Karkardooma District Court, Delhi"],
        policeStations: ["Rajouri Garden, Delhi", "Janakpuri, Delhi", "Tilak Nagar, Delhi", "Punjabi Bagh, Delhi", "Moti Nagar, Delhi"]
      },
      {
        district: "North West Delhi",
        courts: ["Rohini District Court, Delhi"],
        policeStations: ["Rohini, Delhi", "Narela, Delhi", "Bawana, Delhi", "Kanjhawala, Delhi"]
      },
      {
        district: "South West Delhi",
        courts: ["Dwarka District Court, Delhi"],
        policeStations: ["Dwarka, Delhi", "Palam, Delhi", "Najafgarh, Delhi", "Kapashara, Delhi"]
      },
      {
        district: "South East Delhi",
        courts: ["Saket District Court, Delhi"],
        policeStations: ["Sarita Vihar, Delhi", "Badarpur, Delhi", "Jaitpur, Delhi", "Okhla, Delhi"]
      },
      {
        district: "North East Delhi",
        courts: ["Karkardooma District Court, Delhi"],
        policeStations: ["Seelampur, Delhi", "Nand Nagri, Delhi", "Karawal Nagar, Delhi", "Bhajanpura, Delhi"]
      },
      {
        district: "Shahdara",
        courts: ["Karkardooma District Court, Delhi"],
        policeStations: ["Shahdara, Delhi", "Seemapuri, Delhi", "Vivek Vihar, Delhi", "Anand Vihar, Delhi"]
      }
    ]
  },
  {
    state: "Goa",
    districts: [
      {
        district: "Panaji",
        courts: ["Panaji District Court, Panaji", "Bombay High Court (Panaji Bench), Panaji"],
        policeStations: ["Panaji, Panaji", "Mapusa, Panaji", "Margao, Panaji", "Vasco da Gama, Panaji", "Ponda, Panaji"]
      }
    ]
  },
  {
    state: "Gujarat",
    districts: [
      {
        district: "Ahmedabad",
        courts: ["City Civil Court, Ahmedabad", "Gujarat High Court, Ahmedabad"],
        policeStations: ["Navrangpura, Ahmedabad", "Vastrapur, Ahmedabad", "Satellite, Ahmedabad", "Maninagar, Ahmedabad", "Ellisbridge, Ahmedabad", "Sola, Ahmedabad", "Ghatlodia, Ahmedabad", "Vejalpur, Ahmedabad", "Chandkheda, Ahmedabad", "Ranip, Ahmedabad"]
      },
      {
        district: "Surat",
        courts: ["District Court, Surat"],
        policeStations: ["Athwa, Surat", "Katargam, Surat", "Varachha, Surat", "Udhna, Surat", "Sachin, Surat", "Chowk Bazar, Surat", "Dumas, Surat"]
      },
      {
        district: "Vadodara",
        courts: ["District Court, Vadodara"],
        policeStations: ["Sayajigunj, Vadodara", "Manjalpur, Vadodara", "Gotri, Vadodara", "Alkapuri, Vadodara", "Waghodia, Vadodara", "Padra, Vadodara"]
      },
      {
        district: "Surat",
        courts: ["District Court, Surat"],
        policeStations: ["Athwa, Surat", "Katargam, Surat", "Varachha, Surat", "Udhna, Surat", "Sachin, Surat"]
      },
      {
        district: "Rajkot",
        courts: ["Rajkot District Court, Rajkot"],
        policeStations: ["Rajkot, Rajkot", "Morbi, Rajkot", "Jamnagar, Rajkot", "Gondal, Rajkot", "Jetpur, Rajkot"]
      },
      {
        district: "Gandhinagar",
        courts: ["Gandhinagar District Court, Gandhinagar"],
        policeStations: ["Gandhinagar, Gandhinagar", "Kalol, Gandhinagar", "Dehgam, Gandhinagar", "Mansa, Gandhinagar"]
      },
      {
        district: "Bhavnagar",
        courts: ["Bhavnagar District Court, Bhavnagar"],
        policeStations: ["Bhavnagar, Bhavnagar", "Mahuva, Bhavnagar", "Palitana, Bhavnagar", "Sihor, Bhavnagar"]
      },
      {
        district: "Junagadh",
        courts: ["Junagadh District Court, Junagadh"],
        policeStations: ["Junagadh, Junagadh", "Porbandar, Junagadh", "Veraval, Junagadh", "Keshod, Junagadh"]
      },
      {
        district: "Jamnagar",
        courts: ["Jamnagar District Court, Jamnagar"],
        policeStations: ["Jamnagar, Jamnagar", "Dwarka, Jamnagar", "Khambhalia, Jamnagar", "Kalavad, Jamnagar"]
      },
      {
        district: "Anand",
        courts: ["Anand District Court, Anand"],
        policeStations: ["Anand, Anand", "Nadiad, Anand", "Petlad, Anand", "Borsad, Anand"]
      }
    ]
  },
  {
    state: "Haryana",
    districts: [
      {
        district: "Gurugram",
        courts: ["District Court, Gurugram"],
        policeStations: ["DLF Phase 1, Gurugram", "Sector 14, Gurugram", "Sadar, Gurugram", "Sector 29, Gurugram", "Sector 56, Gurugram", "Manesar, Gurugram", "Sohna, Gurugram", "Farrukhnagar, Gurugram", "Pataudi, Gurugram"]
      },
      {
        district: "Faridabad",
        courts: ["District Court, Faridabad"],
        policeStations: ["Sector 21, Faridabad", "Ballabgarh, Faridabad", "NIT, Faridabad", "Old Faridabad, Faridabad", "Tigaon, Faridabad", "Hathin, Faridabad"]
      },
      {
        district: "Panipat",
        courts: ["Panipat District Court, Panipat"],
        policeStations: ["Panipat, Panipat", "Samalkha, Panipat", "Israna, Panipat", "Bapoli, Panipat"]
      },
      {
        district: "Ambala",
        courts: ["Ambala District Court, Ambala"],
        policeStations: ["Ambala City, Ambala", "Ambala Cantt, Ambala", "Naraingarh, Ambala", "Barara, Ambala"]
      },
      {
        district: "Hisar",
        courts: ["Hisar District Court, Hisar"],
        policeStations: ["Hisar, Hisar", "Hansi, Hisar", "Barwala, Hisar", "Adampur, Hisar", "Fatehabad, Hisar"]
      },
      {
        district: "Karnal",
        courts: ["Karnal District Court, Karnal"],
        policeStations: ["Karnal, Karnal", "Panipat, Karnal", "Assandh, Karnal", "Nilokheri, Karnal"]
      },
      {
        district: "Rohtak",
        courts: ["Rohtak District Court, Rohtak"],
        policeStations: ["Rohtak, Rohtak", "Jhajjar, Rohtak", "Bahadurgarh, Rohtak", "Meham, Rohtak"]
      },
      {
        district: "Sonipat",
        courts: ["Sonipat District Court, Sonipat"],
        policeStations: ["Sonipat, Sonipat", "Gohana, Sonipat", "Ganaur, Sonipat", "Kharkhoda, Sonipat"]
      },
      {
        district: "Panchkula",
        courts: ["Panchkula District Court, Panchkula"],
        policeStations: ["Panchkula, Panchkula", "Kalka, Panchkula", "Pinjore, Panchkula", "Raipur Rani, Panchkula"]
      }
    ]
  },
  {
    state: "Himachal Pradesh",
    districts: [
      {
        district: "Shimla",
        courts: ["Shimla District Court, Shimla", "Himachal Pradesh High Court, Shimla"],
        policeStations: ["Shimla Central, Shimla", "New Shimla, Shimla", "Dhalli, Shimla", "Chhota Shimla, Shimla", "Sanjauli, Shimla"]
      },
      {
        district: "Dharamshala",
        courts: ["Dharamshala District Court, Dharamshala"],
        policeStations: ["Dharamshala, Dharamshala", "Palampur, Dharamshala", "Kangra, Dharamshala", "Nurpur, Dharamshala"]
      },
      {
        district: "Mandi",
        courts: ["Mandi District Court, Mandi"],
        policeStations: ["Mandi, Mandi", "Sundernagar, Mandi", "Jogindernagar, Mandi", "Karsog, Mandi"]
      },
      {
        district: "Kullu",
        courts: ["Kullu District Court, Kullu"],
        policeStations: ["Kullu, Kullu", "Manali, Kullu", "Banjar, Kullu", "Anni, Kullu"]
      }
    ]
  },
  {
    state: "Jharkhand",
    districts: [
      {
        district: "Ranchi",
        courts: ["Ranchi District Court, Ranchi", "Jharkhand High Court, Ranchi"],
        policeStations: ["Ranchi Central, Ranchi", "Lalpur, Ranchi", "Doranda, Ranchi", "Hatia, Ranchi", "Jagannathpur, Ranchi", "Namkum, Ranchi", "Kanke, Ranchi"]
      },
      {
        district: "Jamshedpur",
        courts: ["Jamshedpur District Court, Jamshedpur"],
        policeStations: ["Jamshedpur, Jamshedpur", "Adityapur, Jamshedpur", "Golmuri, Jamshedpur", "Bistupur, Jamshedpur"]
      },
      {
        district: "Dhanbad",
        courts: ["Dhanbad District Court, Dhanbad"],
        policeStations: ["Dhanbad, Dhanbad", "Jharia, Dhanbad", "Katras, Dhanbad", "Sindri, Dhanbad", "Govindpur, Dhanbad"]
      },
      {
        district: "Bokaro",
        courts: ["Bokaro District Court, Bokaro"],
        policeStations: ["Bokaro, Bokaro", "Chas, Bokaro", "Bermo, Bokaro", "Petarwar, Bokaro"]
      },
      {
        district: "Hazaribagh",
        courts: ["Hazaribagh District Court, Hazaribagh"],
        policeStations: ["Hazaribagh, Hazaribagh", "Ramgarh, Hazaribagh", "Koderma, Hazaribagh", "Chatra, Hazaribagh"]
      }
    ]
  },
  {
    state: "Karnataka",
    districts: [
      {
        district: "Bengaluru Urban",
        courts: ["City Civil Court, Bengaluru", "Karnataka High Court, Bengaluru", "Family Court, Bengaluru", "Labour Court, Bengaluru"],
        policeStations: ["Cubbon Park, Bengaluru", "Whitefield, Bengaluru", "Koramangala, Bengaluru", "Jayanagar, Bengaluru", "Electronic City, Bengaluru", "Indiranagar, Bengaluru", "Marathahalli, Bengaluru", "HSR Layout, Bengaluru", "Yelahanka, Bengaluru", "Rajarajeshwari Nagar, Bengaluru", "Banashankari, Bengaluru", "Malleswaram, Bengaluru", "Yeshwanthpur, Bengaluru", "Peenya, Bengaluru", "Hebbal, Bengaluru"]
      },
      {
        district: "Bengaluru Rural",
        courts: ["Bengaluru Rural District Court, Bengaluru"],
        policeStations: ["Devanahalli, Bengaluru", "Doddaballapur, Bengaluru", "Hosakote, Bengaluru", "Nelamangala, Bengaluru"]
      },
      {
        district: "Mysuru",
        courts: ["Mysuru District Court, Mysuru"],
        policeStations: ["Mysuru Central, Mysuru", "VV Mohalla, Mysuru", "Nazarbad, Mysuru", "Kuvempunagar, Mysuru", "Saraswathipuram, Mysuru", "Udayagiri, Mysuru", "Hebbal, Mysuru"]
      },
      {
        district: "Hubballi-Dharwad",
        courts: ["Hubballi-Dharwad District Court, Hubballi", "Karnataka High Court (Dharwad Bench), Dharwad"],
        policeStations: ["Hubballi, Hubballi", "Dharwad, Hubballi", "Gadag, Hubballi", "Haveri, Hubballi"]
      },
      {
        district: "Mangaluru",
        courts: ["Mangaluru District Court, Mangaluru"],
        policeStations: ["Mangaluru, Mangaluru", "Udupi, Mangaluru", "Karkala, Mangaluru", "Puttur, Mangaluru"]
      },
      {
        district: "Belagavi",
        courts: ["Belagavi District Court, Belagavi"],
        policeStations: ["Belagavi, Belagavi", "Gokak, Belagavi", "Chikkodi, Belagavi", "Athani, Belagavi", "Raibag, Belagavi"]
      },
      {
        district: "Kalaburagi",
        courts: ["Kalaburagi District Court, Kalaburagi"],
        policeStations: ["Kalaburagi, Kalaburagi", "Bidar, Kalaburagi", "Yadgir, Kalaburagi", "Raichur, Kalaburagi"]
      },
      {
        district: "Davanagere",
        courts: ["Davanagere District Court, Davanagere"],
        policeStations: ["Davanagere, Davanagere", "Harihar, Davanagere", "Chitradurga, Davanagere", "Honnali, Davanagere"]
      },
      {
        district: "Shivamogga",
        courts: ["Shivamogga District Court, Shivamogga"],
        policeStations: ["Shivamogga, Shivamogga", "Bhadravati, Shivamogga", "Sagar, Shivamogga", "Thirthahalli, Shivamogga"]
      }
    ]
  },
  {
    state: "Kerala",
    districts: [
      {
        district: "Thiruvananthapuram",
        courts: ["District Court, Thiruvananthapuram", "Kerala High Court, Kochi"],
        policeStations: ["Thiruvananthapuram Central, Thiruvananthapuram", "Kazhakootam, Thiruvananthapuram", "Neyyattinkara, Thiruvananthapuram", "Attingal, Thiruvananthapuram", "Nedumangad, Thiruvananthapuram"]
      },
      {
        district: "Kochi",
        courts: ["Ernakulam District Court, Kochi", "Kerala High Court, Kochi"],
        policeStations: ["Marine Drive, Kochi", "Kaloor, Kochi", "Edappally, Kochi", "Fort Kochi, Kochi", "Mattancherry, Kochi", "Aluva, Kochi", "Perumbavoor, Kochi", "Angamaly, Kochi"]
      },
      {
        district: "Kozhikode",
        courts: ["Kozhikode District Court, Kozhikode"],
        policeStations: ["Kozhikode, Kozhikode", "Vadakara, Kozhikode", "Koyilandy, Kozhikode", "Thamarassery, Kozhikode"]
      },
      {
        district: "Thrissur",
        courts: ["Thrissur District Court, Thrissur"],
        policeStations: ["Thrissur, Thrissur", "Guruvayur, Thrissur", "Chalakudy, Thrissur", "Kunnamkulam, Thrissur", "Irinjalakuda, Thrissur"]
      },
      {
        district: "Kollam",
        courts: ["Kollam District Court, Kollam"],
        policeStations: ["Kollam, Kollam", "Punalur, Kollam", "Karunagappally, Kollam", "Kottarakkara, Kollam"]
      },
      {
        district: "Alappuzha",
        courts: ["Alappuzha District Court, Alappuzha"],
        policeStations: ["Alappuzha, Alappuzha", "Cherthala, Alappuzha", "Kayamkulam, Alappuzha", "Mavelikkara, Alappuzha"]
      },
      {
        district: "Kottayam",
        courts: ["Kottayam District Court, Kottayam"],
        policeStations: ["Kottayam, Kottayam", "Changanassery, Kottayam", "Pala, Kottayam", "Vaikom, Kottayam", "Kanjirappally, Kottayam"]
      },
      {
        district: "Kannur",
        courts: ["Kannur District Court, Kannur"],
        policeStations: ["Kannur, Kannur", "Thalassery, Kannur", "Payyanur, Kannur", "Taliparamba, Kannur"]
      }
    ]
  },
  {
    state: "Madhya Pradesh",
    districts: [
      {
        district: "Bhopal",
        courts: ["Bhopal District Court, Bhopal", "Madhya Pradesh High Court, Bhopal"],
        policeStations: ["Arera Hills, Bhopal", "MP Nagar, Bhopal", "Habibganj, Bhopal", "Kotwali, Bhopal", "Shahpura, Bhopal", "Bairagarh, Bhopal", "Govindpura, Bhopal", "Kamla Nagar, Bhopal"]
      },
      {
        district: "Indore",
        courts: ["Indore District Court, Indore", "Madhya Pradesh High Court (Indore Bench), Indore"],
        policeStations: ["Indore Central, Indore", "Vijay Nagar, Indore", "Palasia, Indore", "Mhow, Indore", "Rau, Indore", "Khandwa Road, Indore", "Lasudia, Indore", "Khajrana, Indore"]
      },
      {
        district: "Gwalior",
        courts: ["Gwalior District Court, Gwalior", "Madhya Pradesh High Court (Gwalior Bench), Gwalior"],
        policeStations: ["Gwalior, Gwalior", "Morar, Gwalior", "Lashkar, Gwalior", "Dabra, Gwalior", "Bhitarwar, Gwalior"]
      },
      {
        district: "Jabalpur",
        courts: ["Jabalpur District Court, Jabalpur", "Madhya Pradesh High Court, Jabalpur"],
        policeStations: ["Jabalpur, Jabalpur", "Gorakhpur, Jabalpur", "Mandla, Jabalpur", "Seoni, Jabalpur", "Narsinghpur, Jabalpur"]
      },
      {
        district: "Ujjain",
        courts: ["Ujjain District Court, Ujjain"],
        policeStations: ["Ujjain, Ujjain", "Mahidpur, Ujjain", "Nagda, Ujjain", "Tarana, Ujjain"]
      },
      {
        district: "Sagar",
        courts: ["Sagar District Court, Sagar"],
        policeStations: ["Sagar, Sagar", "Bina, Sagar", "Rahatgarh, Sagar", "Khurai, Sagar"]
      },
      {
        district: "Rewa",
        courts: ["Rewa District Court, Rewa"],
        policeStations: ["Rewa, Rewa", "Satna, Rewa", "Sidhi, Rewa", "Singrauli, Rewa"]
      },
      {
        district: "Guna",
        courts: ["Guna District Court, Guna"],
        policeStations: ["Guna, Guna", "Ashok Nagar, Guna", "Shivpuri, Guna", "Vidisha, Guna"]
      }
    ]
  },
  {
    state: "Maharashtra",
    districts: [
      {
        district: "Mumbai City",
        courts: ["City Civil & Sessions Court, Mumbai", "Bombay High Court, Mumbai", "Family Court, Mumbai", "Small Causes Court, Mumbai", "Labour Court, Mumbai", "NDPS Court, Mumbai", "MACT Court, Mumbai"],
        policeStations: ["Colaba, Mumbai", "Andheri, Mumbai", "Bandra, Mumbai", "Juhu, Mumbai", "Dadar, Mumbai", "Worli, Mumbai", "Powai, Mumbai", "BKC, Mumbai", "Malad, Mumbai", "Borivali, Mumbai", "Kandivali, Mumbai", "Goregaon, Mumbai", "Jogeshwari, Mumbai", "Vile Parle, Mumbai", "Santacruz, Mumbai", "Khar, Mumbai", "Kharghar, Mumbai", "Vashi, Mumbai"]
      },
      {
        district: "Mumbai Suburban",
        courts: ["Borivali District Court, Mumbai", "Andheri District Court, Mumbai", "Bandra District Court, Mumbai", "Dadar District Court, Mumbai"],
        policeStations: ["Andheri, Mumbai", "Bandra, Mumbai", "Juhu, Mumbai", "Dadar, Mumbai", "Malad, Mumbai", "Borivali, Mumbai", "Kandivali, Mumbai", "Goregaon, Mumbai", "Jogeshwari, Mumbai", "Vile Parle, Mumbai", "Santacruz, Mumbai", "Khar, Mumbai", "Kurla, Mumbai", "Chembur, Mumbai", "Ghatkopar, Mumbai", "Mulund, Mumbai", "Bhandup, Mumbai", "Vikhroli, Mumbai"]
      },
      {
        district: "Thane",
        courts: ["Thane District Court, Thane", "Thane Family Court, Thane"],
        policeStations: ["Thane Nagar, Thane", "Kasarvadavali, Thane", "Mumbra, Thane", "Kalwa, Thane", "Bhiwandi, Thane", "Ulhasnagar, Thane", "Ambernath, Thane", "Badlapur, Thane", "Dombivli, Thane", "Kalyan, Thane"]
      },
      {
        district: "Navi Mumbai",
        courts: ["Navi Mumbai District Court, Navi Mumbai"],
        policeStations: ["Vashi, Navi Mumbai", "Nerul, Navi Mumbai", "CBD Belapur, Navi Mumbai", "Kharghar, Navi Mumbai", "Panvel, Navi Mumbai", "Kamothe, Navi Mumbai", "Airoli, Navi Mumbai", "Kharghar, Navi Mumbai"]
      },
      {
        district: "Pune",
        courts: ["Shivajinagar District Court, Pune", "Pimpri-Chinchwad District Court, Pune", "Pune Family Court, Pune", "Bombay High Court (Pune Bench), Pune"],
        policeStations: ["Koregaon Park, Pune", "Kothrud, Pune", "Hinjewadi, Pune", "Yerwada, Pune", "Wakad, Pune", "Baner, Pune", "Viman Nagar, Pune", "Khadki, Pune", "Deccan Gymkhana, Pune", "Swargate, Pune", "Bibwewadi, Pune", "Hadapsar, Pune", "Wanowrie, Pune", "Kondhwa, Pune", "Mundhwa, Pune"]
      },
      {
        district: "Nagpur",
        courts: ["Nagpur District Court, Nagpur", "Bombay High Court (Nagpur Bench), Nagpur"],
        policeStations: ["Sitabuldi, Nagpur", "Dharampeth, Nagpur", "Sadar, Nagpur", "Gittikhadan, Nagpur", "Wadi, Nagpur", "Hingna, Nagpur", "Butibori, Nagpur", "Kamptee, Nagpur"]
      },
      {
        district: "Nashik",
        courts: ["Nashik District Court, Nashik"],
        policeStations: ["Nashik Road, Nashik", "Panchavati, Nashik", "CIDCO, Nashik", "Satpur, Nashik", "Sinnar, Nashik", "Igatpuri, Nashik"]
      },
      {
        district: "Aurangabad",
        courts: ["Aurangabad District Court, Aurangabad", "Bombay High Court (Aurangabad Bench), Aurangabad"],
        policeStations: ["Aurangabad, Aurangabad", "Jalna, Aurangabad", "Beed, Aurangabad", "Osmanabad, Aurangabad", "Latur, Aurangabad", "Parbhani, Aurangabad"]
      },
      {
        district: "Kolhapur",
        courts: ["Kolhapur District Court, Kolhapur"],
        policeStations: ["Kolhapur, Kolhapur", "Sangli, Kolhapur", "Miraj, Kolhapur", "Ichalkaranji, Kolhapur"]
      },
      {
        district: "Solapur",
        courts: ["Solapur District Court, Solapur"],
        policeStations: ["Solapur, Solapur", "Pandharpur, Solapur", "Barshi, Solapur", "Akkalkot, Solapur"]
      }
    ]
  },
  {
    state: "Odisha",
    districts: [
      {
        district: "Bhubaneswar",
        courts: ["Bhubaneswar District Court, Bhubaneswar", "Orissa High Court, Cuttack"],
        policeStations: ["Saheed Nagar, Bhubaneswar", "Nayapalli, Bhubaneswar", "Khandagiri, Bhubaneswar", "Mancheswar, Bhubaneswar", "Chandrasekharpur, Bhubaneswar", "Laxmisagar, Bhubaneswar", "Badagada, Bhubaneswar", "Airport, Bhubaneswar"]
      },
      {
        district: "Cuttack",
        courts: ["Cuttack District Court, Cuttack", "Orissa High Court, Cuttack"],
        policeStations: ["Cuttack, Cuttack", "Choudwar, Cuttack", "Jagatpur, Cuttack", "Banki, Cuttack", "Athagarh, Cuttack"]
      },
      {
        district: "Puri",
        courts: ["Puri District Court, Puri"],
        policeStations: ["Puri, Puri", "Konark, Puri", "Brahmagiri, Puri", "Satapada, Puri"]
      },
      {
        district: "Sambalpur",
        courts: ["Sambalpur District Court, Sambalpur"],
        policeStations: ["Sambalpur, Sambalpur", "Jharsuguda, Sambalpur", "Deogarh, Sambalpur", "Sundargarh, Sambalpur"]
      },
      {
        district: "Balasore",
        courts: ["Balasore District Court, Balasore"],
        policeStations: ["Balasore, Balasore", "Bhadrak, Balasore", "Jaleswar, Balasore", "Soro, Balasore"]
      }
    ]
  },
  {
    state: "Punjab",
    districts: [
      {
        district: "Ludhiana",
        courts: ["Ludhiana District Court, Ludhiana"],
        policeStations: ["Ludhiana Central, Ludhiana", "Model Town, Ludhiana", "Sarabha Nagar, Ludhiana", "Dugri, Ludhiana", "Jagraon, Ludhiana", "Khanna, Ludhiana", "Samrala, Ludhiana"]
      },
      {
        district: "Amritsar",
        courts: ["Amritsar District Court, Amritsar"],
        policeStations: ["Amritsar Central, Amritsar", "Civil Lines, Amritsar", "Ajnala, Amritsar", "Jandiala, Amritsar", "Majitha, Amritsar", "Rayya, Amritsar"]
      },
      {
        district: "Jalandhar",
        courts: ["Jalandhar District Court, Jalandhar"],
        policeStations: ["Jalandhar, Jalandhar", "Phillaur, Jalandhar", "Nakodar, Jalandhar", "Phagwara, Jalandhar", "Adampur, Jalandhar"]
      },
      {
        district: "Patiala",
        courts: ["Patiala District Court, Patiala"],
        policeStations: ["Patiala, Patiala", "Rajpura, Patiala", "Nabha, Patiala", "Samana, Patiala", "Dera Bassi, Patiala"]
      },
      {
        district: "Bathinda",
        courts: ["Bathinda District Court, Bathinda"],
        policeStations: ["Bathinda, Bathinda", "Rampura Phul, Bathinda", "Maur, Bathinda", "Talwandi Sabo, Bathinda", "Mansa, Bathinda"]
      },
      {
        district: "Mohali (SAS Nagar)",
        courts: ["Mohali District Court, Mohali"],
        policeStations: ["Mohali, Mohali", "Zirakpur, Mohali", "Khara, Mohali", "Dera Bassi, Mohali", "Banur, Mohali"]
      }
    ]
  },
  {
    state: "Rajasthan",
    districts: [
      {
        district: "Jaipur",
        courts: ["Jaipur District Court, Jaipur", "Rajasthan High Court, Jaipur", "Jaipur Family Court, Jaipur"],
        policeStations: ["Malviya Nagar, Jaipur", "Vaishali Nagar, Jaipur", "Mansarovar, Jaipur", "Sanganer, Jaipur", "Jhotwara, Jaipur", "Vidhyadhar Nagar, Jaipur", "Shastri Nagar, Jaipur", "Bani Park, Jaipur", "Amer, Jaipur", "Chomu, Jaipur", "Bagru, Jaipur"]
      },
      {
        district: "Jodhpur",
        courts: ["Jodhpur District Court, Jodhpur", "Rajasthan High Court, Jodhpur"],
        policeStations: ["Jodhpur Central, Jodhpur", "Sardarpura, Jodhpur", "Ratanada, Jodhpur", "Shastri Nagar, Jodhpur", "Mandor, Jodhpur", "Bhopalgarh, Jodhpur", "Phalodi, Jodhpur", "Bilara, Jodhpur"]
      },
      {
        district: "Udaipur",
        courts: ["Udaipur District Court, Udaipur"],
        policeStations: ["Udaipur Central, Udaipur", "Hiran Magri, Udaipur", "Gogunda, Udaipur", "Kherwara, Udaipur", "Salumbar, Udaipur", "Mavli, Udaipur"]
      },
      {
        district: "Kota",
        courts: ["Kota District Court, Kota"],
        policeStations: ["Kota, Kota", "Bundi, Kota", "Baran, Kota", "Jhalawar, Kota", "Ramganj Mandi, Kota"]
      },
      {
        district: "Ajmer",
        courts: ["Ajmer District Court, Ajmer"],
        policeStations: ["Ajmer, Ajmer", "Kishangarh, Ajmer", "Beawar, Ajmer", "Kekri, Ajmer", "Nasirabad, Ajmer"]
      },
      {
        district: "Bikaner",
        courts: ["Bikaner District Court, Bikaner"],
        policeStations: ["Bikaner, Bikaner", "Nokha, Bikaner", "Sri Dungargarh, Bikaner", "Lunkaransar, Bikaner", "Khajuwala, Bikaner"]
      },
      {
        district: "Alwar",
        courts: ["Alwar District Court, Alwar"],
        policeStations: ["Alwar, Alwar", "Behror, Alwar", "Tijara, Alwar", "Kishangarh Bas, Alwar", "Mundawar, Alwar"]
      }
    ]
  },
  {
    state: "Tamil Nadu",
    districts: [
      {
        district: "Chennai",
        courts: ["City Civil Court, Chennai", "Chengalpattu District Court, Chennai", "Madras High Court, Chennai", "Chennai Family Court, Chennai", "Chennai Labour Court, Chennai"],
        policeStations: ["T. Nagar, Chennai", "Anna Nagar, Chennai", "Mylapore, Chennai", "Adyar, Chennai", "Egmore, Chennai", "Kilpauk, Chennai", "Perambur, Chennai", "Vyasarpadi, Chennai", "Washermanpet, Chennai", "Royapuram, Chennai", "Triplicane, Chennai", "Saidapet, Chennai", "Velachery, Chennai", "Guindy, Chennai", "Tambaram, Chennai", "Pallavaram, Chennai", "Chromepet, Chennai", "Tambaram, Chennai", "Avadi, Chennai", "Poonamallee, Chennai"]
      },
      {
        district: "Coimbatore",
        courts: ["Coimbatore District Court, Coimbatore", "Madras High Court (Coimbatore Bench), Coimbatore"],
        policeStations: ["Coimbatore Central, Coimbatore", "Peelamedu, Coimbatore", "R.S. Puram, Coimbatore", "Singanallur, Coimbatore", "Saravanampatti, Coimbatore", "Gandhipuram, Coimbatore", "Ukkadam, Coimbatore", "Podanur, Coimbatore", "Mettupalayam, Coimbatore", "Pollachi, Coimbatore", "Tiruppur, Coimbatore"]
      },
      {
        district: "Madurai",
        courts: ["Madurai District Court, Madurai", "Madras High Court (Madurai Bench), Madurai"],
        policeStations: ["Madurai Central, Madurai", "Tallakulam, Madurai", "K.K. Nagar, Madurai", "Thirunagar, Madurai", "Melur, Madurai", "Usilampatti, Madurai", "Thirumangalam, Madurai"]
      },
      {
        district: "Tiruchirappalli",
        courts: ["Tiruchirappalli District Court, Tiruchirappalli"],
        policeStations: ["Tiruchirappalli, Tiruchirappalli", "Thuraiyur, Tiruchirappalli", "Manapparai, Tiruchirappalli", "Musiri, Tiruchirappalli", "Lalgudi, Tiruchirappalli"]
      },
      {
        district: "Salem",
        courts: ["Salem District Court, Salem"],
        policeStations: ["Salem, Salem", "Attur, Salem", "Mettur, Salem", "Sankari, Salem", "Edappadi, Salem", "Omalur, Salem"]
      },
      {
        district: "Tirunelveli",
        courts: ["Tirunelveli District Court, Tirunelveli", "Madras High Court (Madurai Bench), Tirunelveli"],
        policeStations: ["Tirunelveli, Tirunelveli", "Palayamkottai, Tirunelveli", "Tenakasi, Tirunelveli", "Ambasamudram, Tirunelveli", "Sankarankovil, Tirunelveli"]
      },
      {
        district: "Vellore",
        courts: ["Vellore District Court, Vellore"],
        policeStations: ["Vellore, Vellore", "Katpadi, Vellore", "Arcot, Vellore", "Ranipet, Vellore", "Tirupattur, Vellore", "Gudiyattam, Vellore"]
      },
      {
        district: "Erode",
        courts: ["Erode District Court, Erode"],
        policeStations: ["Erode, Erode", "Gobichettipalayam, Erode", "Sathyamangalam, Erode", "Bhavani, Erode", "Perundurai, Erode"]
      },
      {
        district: "Tiruppur",
        courts: ["Tiruppur District Court, Tiruppur"],
        policeStations: ["Tiruppur, Tiruppur", "Dharapuram, Tiruppur", "Udumalpet, Tiruppur", "Avinashi, Tiruppur", "Kangayam, Tiruppur"]
      }
    ]
  },
  {
    state: "Telangana",
    districts: [
      {
        district: "Hyderabad",
        courts: ["City Civil Court, Hyderabad", "Ranga Reddy District Court, Hyderabad", "Telangana High Court, Hyderabad", "Hyderabad Family Court, Hyderabad", "Hyderabad Labour Court, Hyderabad", "Hyderabad Commercial Court, Hyderabad"],
        policeStations: ["Banjara Hills, Hyderabad", "Begumpet, Hyderabad", "Jubilee Hills, Hyderabad", "Gachibowli, Hyderabad", "Secunderabad, Hyderabad", "Madhapur, Hyderabad", "Kukatpally, Hyderabad", "Miyapur, Hyderabad", "Kompally, Hyderabad", "Alwal, Hyderabad", "Balanagar, Hyderabad", "Malkajgiri, Hyderabad", "Uppal, Hyderabad", "LB Nagar, Hyderabad", "Vanastalipuram, Hyderabad", "Hayathnagar, Hyderabad", "Ibrahimpatnam, Hyderabad", "Maheshwaram, Hyderabad"]
      },
      {
        district: "Warangal",
        courts: ["Warangal District Court, Warangal"],
        policeStations: ["Warangal, Warangal", "Hanamkonda, Warangal", "Kazipet, Warangal", "Mahabubabad, Warangal", "Jangaon, Warangal", "Bhupalpally, Warangal"]
      },
      {
        district: "Karimnagar",
        courts: ["Karimnagar District Court, Karimnagar"],
        policeStations: ["Karimnagar, Karimnagar", "Jagtial, Karimnagar", "Peddapalli, Karimnagar", "Sircilla, Karimnagar"]
      },
      {
        district: "Khammam",
        courts: ["Khammam District Court, Khammam"],
        policeStations: ["Khammam, Khammam", "Kothagudem, Khammam", "Paloncha, Khammam", "Bhadrachalam, Khammam"]
      },
      {
        district: "Nizamabad",
        courts: ["Nizamabad District Court, Nizamabad"],
        policeStations: ["Nizamabad, Nizamabad", "Kamareddy, Nizamabad", "Bodhan, Nizamabad", "Armoor, Nizamabad"]
      },
      {
        district: "Mahbubnagar",
        courts: ["Mahbubnagar District Court, Mahbubnagar"],
        policeStations: ["Mahbubnagar, Mahbubnagar", "Narayanpet, Mahbubnagar", "Jogulamba Gadwal, Mahbubnagar", "Wanaparthy, Mahbubnagar"]
      }
    ]
  },
  {
    state: "Uttar Pradesh",
    districts: [
      {
        district: "Lucknow",
        courts: ["Lucknow District Court, Lucknow", "Allahabad High Court (Lucknow Bench), Lucknow", "Lucknow Family Court, Lucknow", "Lucknow Labour Court, Lucknow"],
        policeStations: ["Hazratganj, Lucknow", "Gomti Nagar, Lucknow", "Aliganj, Lucknow", "Maharajganj, Lucknow", "Indira Nagar, Lucknow", "Vikas Nagar, Lucknow", "Chinhat, Lucknow", "Madiyaon, Lucknow", "Kakori, Lucknow", "Mohanlalganj, Lucknow", "Malihabad, Lucknow", "Bakshi Ka Talab, Lucknow"]
      },
      {
        district: "Kanpur Nagar",
        courts: ["Kanpur District Court, Kanpur", "Allahabad High Court (Kanpur Bench), Kanpur"],
        policeStations: ["Swaroop Nagar, Kanpur", "Kidwai Nagar, Kanpur", "Kakadeo, Kanpur", "Calcutta, Kanpur", "Govind Nagar, Kanpur", "Naubasta, Kanpur", "Govindpuri, Kanpur", "Jajmau, Kanpur", "Chakeri, Kanpur", "Bithoor, Kanpur"]
      },
      {
        district: "Agra",
        courts: ["Agra District Court, Agra", "Allahabad High Court (Agra Bench), Agra"],
        policeStations: ["Agra Central, Agra", "Sadar, Agra", "Hariparvat, Agra", "Taj Ganj, Agra", "Etmadpur, Agra", "Fatehpur Sikri, Agra", "Kiraoli, Agra", "Bah, Agra"]
      },
      {
        district: "Varanasi",
        courts: ["Varanasi District Court, Varanasi", "Allahabad High Court (Varanasi Bench), Varanasi"],
        policeStations: ["Varanasi Central, Varanasi", "Sigra, Varanasi", "Lanka, Varanasi", "Chetganj, Varanasi", "Bhelupur, Varanasi", "Dashaswamedh, Varanasi", "Kotwali, Varanasi", "Adampur, Varanasi", "Ramnagar, Varanasi", "Mughalsarai, Varanasi"]
      },
      {
        district: "Prayagraj (Allahabad)",
        courts: ["Allahabad District Court, Allahabad", "Allahabad High Court, Allahabad"],
        policeStations: ["Civil Lines, Allahabad", "Colonelganj, Allahabad", "Dareaganj, Allahabad", "Karnalganj, Allahabad", "Khuldabad, Allahabad", "Naini, Allahabad", "Jhunsi, Allahabad", "Phulpur, Allahabad", "Koraon, Allahabad"]
      },
      {
        district: "Gorakhpur",
        courts: ["Gorakhpur District Court, Gorakhpur"],
        policeStations: ["Gorakhpur, Gorakhpur", "Basti, Gorakhpur", "Deoria, Gorakhpur", "Kushinagar, Gorakhpur", "Maharajganj, Gorakhpur", "Siddharthnagar, Gorakhpur"]
      },
      {
        district: "Meerut",
        courts: ["Meerut District Court, Meerut", "Allahabad High Court (Meerut Bench), Meerut"],
        policeStations: ["Meerut Central, Meerut", "Sadar Bazar, Meerut", "Kanker Khera, Meerut", "Lal Kurti, Meerut", "Nauchandi, Meerut", "Partapur, Meerut", "Mawana, Meerut", "Sardhana, Meerut", "Hapur, Meerut"]
      },
      {
        district: "Ghaziabad",
        courts: ["Ghaziabad District Court, Ghaziabad"],
        policeStations: ["Kavi Nagar, Ghaziabad", "Sahibabad, Ghaziabad", "Indirapuram, Ghaziabad", "Vijay Nagar, Ghaziabad", "Modinagar, Ghaziabad", "Muradnagar, Ghaziabad", "Loni, Ghaziabad", "Dadri, Ghaziabad"]
      },
      {
        district: "Noida (Gautam Buddh Nagar)",
        courts: ["District Court, Gautam Buddh Nagar (Noida)"],
        policeStations: ["Noida Sector 20, Noida", "Noida Sector 63, Noida", "Greater Noida, Noida", "Dadri, Noida", "Jewar, Noida", "Surajpur, Noida", "Kasna, Noida"]
      },
      {
        district: "Bareilly",
        courts: ["Bareilly District Court, Bareilly"],
        policeStations: ["Bareilly, Bareilly", "Budaun, Bareilly", "Pilibhit, Bareilly", "Shahjahanpur, Bareilly", "Farrukhabad, Bareilly"]
      },
      {
        district: "Moradabad",
        courts: ["Moradabad District Court, Moradabad"],
        policeStations: ["Moradabad, Moradabad", "Rampur, Moradabad", "Sambhal, Moradabad", "Amroha, Moradabad", "Bijnor, Moradabad"]
      },
      {
        district: "Aligarh",
        courts: ["Aligarh District Court, Aligarh"],
        policeStations: ["Aligarh, Aligarh", "Hathras, Aligarh", "Etah, Aligarh", "Kasganj, Aligarh"]
      },
      {
        district: "Mathura",
        courts: ["Mathura District Court, Mathura"],
        policeStations: ["Mathura, Mathura", "Vrindavan, Mathura", "Govardhan, Mathura", "Chhata, Mathura", "Kosi Kalan, Mathura"]
      },
      {
        district: "Jhansi",
        courts: ["Jhansi District Court, Jhansi"],
        policeStations: ["Jhansi, Jhansi", "Lalitpur, Jhansi", "Jalaun, Jhansi", "Hamirpur, Jhansi", "Banda, Jhansi"]
      },
      {
        district: "Muzaffarnagar",
        courts: ["Muzaffarnagar District Court, Muzaffarnagar"],
        policeStations: ["Muzaffarnagar, Muzaffarnagar", "Shamli, Muzaffarnagar", "Kairana, Muzaffarnagar", "Budhana, Muzaffarnagar"]
      },
      {
        district: "Saharanpur",
        courts: ["Saharanpur District Court, Saharanpur"],
        policeStations: ["Saharanpur, Saharanpur", "Deoband, Saharanpur", "Nakur, Saharanpur", "Rampur, Saharanpur"]
      }
    ]
  },
  {
    state: "Uttarakhand",
    districts: [
      {
        district: "Dehradun",
        courts: ["Dehradun District Court, Dehradun", "Uttarakhand High Court, Nainital"],
        policeStations: ["Dehradun Central, Dehradun", "Rajpur, Dehradun", "Clement Town, Dehradun", "Putha, Dehradun", "Sahaspur, Dehradun", "Doiwala, Dehradun", "Rishikesh, Dehradun", "Mussoorie, Dehradun"]
      },
      {
        district: "Haridwar",
        courts: ["Haridwar District Court, Haridwar"],
        policeStations: ["Haridwar, Haridwar", "Roorkee, Haridwar", "Laksar, Haridwar", "Bhagwanpur, Haridwar", "Rishikesh, Haridwar"]
      },
      {
        district: "Nainital",
        courts: ["Nainital District Court, Nainital", "Uttarakhand High Court, Nainital"],
        policeStations: ["Nainital, Nainital", "Haldwani, Nainital", "Ramnagar, Nainital", "Kashipur, Nainital", "Kichha, Nainital"]
      }
    ]
  },
  {
    state: "West Bengal",
    districts: [
      {
        district: "Kolkata",
        courts: ["City Civil Court, Kolkata", "Alipore District Court, Kolkata", "Barasat District Court, Kolkata", "Calcutta High Court, Kolkata", "Kolkata Family Court, Kolkata", "Kolkata Labour Court, Kolkata", "Bankshall Court, Kolkata"],
        policeStations: ["Park Street, Kolkata", "Ballygunge, Kolkata", "Salt Lake, Kolkata", "New Market, Kolkata", "Tollygunge, Kolkata", "Jadavpur, Kolkata", "Behala, Kolkata", "Alipore, Kolkata", "Hastings, Kolkata", "Watgunge, Kolkata", "Entally, Kolkata", "Burrabazar, Kolkata", "Jorasanko, Kolkata", "Shyampukur, Kolkata", "Girish Park, Kolkata", "Taltala, Kolkata", "Bowbazar, Kolkata", "Muchipara, Kolkata"]
      },
      {
        district: "Howrah",
        courts: ["Howrah District Court, Howrah"],
        policeStations: ["Howrah, Howrah", "Shibpur, Howrah", "Bally, Howrah", "Uluberia, Howrah", "Domjur, Howrah", "Sankrail, Howrah"]
      },
      {
        district: "North 24 Parganas",
        courts: ["Barasat District Court, Barasat"],
        policeStations: ["Barasat, Barasat", "Barrackpore, Barasat", "Basirhat, Barasat", "Bongaon, Barasat", "Habra, Barasat", "Ashoknagar, Barasat"]
      },
      {
        district: "South 24 Parganas",
        courts: ["Alipore District Court, Kolkata"],
        policeStations: ["Alipore, South 24 Parganas", "Diamond Harbour, South 24 Parganas", "Canning, South 24 Parganas", "Kakdwip, South 24 Parganas", "Sonarpur, South 24 Parganas", "Baruipur, South 24 Parganas"]
      },
      {
        district: "Hooghly",
        courts: ["Hooghly District Court, Hooghly"],
        policeStations: ["Hooghly, Hooghly", "Chandannagar, Hooghly", "Serampore, Hooghly", "Arambagh, Hooghly", "Chinsurah, Hooghly", "Singur, Hooghly"]
      },
      {
        district: "Burdwan",
        courts: ["Burdwan District Court, Burdwan"],
        policeStations: ["Burdwan, Burdwan", "Durgapur, Burdwan", "Asansol, Burdwan", "Kalna, Burdwan", "Katwa, Burdwan"]
      },
      {
        district: "Nadia",
        courts: ["Nadia District Court, Nadia"],
        policeStations: ["Nadia, Nadia", "Krishnanagar, Nadia", "Ranaghat, Nadia", "Santipur, Nadia", "Kalyani, Nadia"]
      },
      {
        district: "Murshidabad",
        courts: ["Murshidabad District Court, Murshidabad"],
        policeStations: ["Murshidabad, Murshidabad", "Berhampore, Murshidabad", "Jangipur, Murshidabad", "Kandi, Murshidabad", "Lalbagh, Murshidabad"]
      },
      {
        district: "Maldah",
        courts: ["Maldah District Court, Maldah"],
        policeStations: ["Maldah, Maldah", "English Bazar, Maldah", "Raiganj, Maldah", "Chanchal, Maldah"]
      },
      {
        district: "Darjeeling",
        courts: ["Darjeeling District Court, Darjeeling"],
        policeStations: ["Darjeeling, Darjeeling", "Kalimpong, Darjeeling", "Kurseong, Darjeeling", "Siliguri, Darjeeling"]
      },
      {
        district: "Jalpaiguri",
        courts: ["Jalpaiguri District Court, Jalpaiguri"],
        policeStations: ["Jalpaiguri, Jalpaiguri", "Alipurduar, Jalpaiguri", "Cooch Behar, Jalpaiguri", "Malbazar, Jalpaiguri"]
      }
    ]
  },
  {
    state: "Jammu & Kashmir",
    districts: [
      {
        district: "Srinagar",
        courts: ["Srinagar District Court, Srinagar", "J&K High Court (Srinagar Bench), Srinagar"],
        policeStations: ["Srinagar Central, Srinagar", "Rajbagh, Srinagar", "Budgam, Srinagar", "Ganderbal, Srinagar", "Pampore, Srinagar", "Pulwama, Srinagar"]
      },
      {
        district: "Jammu",
        courts: ["Jammu District Court, Jammu", "J&K High Court (Jammu Bench), Jammu"],
        policeStations: ["Jammu Central, Jammu", "Gandhi Nagar, Jammu", "Reasi, Jammu", "Udhampur, Jammu", "Kathua, Jammu", "Samba, Jammu", "Rajouri, Jammu", "Poonch, Jammu"]
      }
    ]
  },
  {
    state: "Ladakh",
    districts: [
      {
        district: "Leh",
        courts: ["Leh District Court, Leh"],
        policeStations: ["Leh, Leh", "Nubra, Leh", "Kargil, Leh"]
      }
    ]
  }
];

// Helper functions for cascading dropdowns
export function getStates() {
  return STATE_DISTRICT_DATA.map(d => d.state).sort();
}

export function getDistrictsForState(state) {
  const found = STATE_DISTRICT_DATA.find(d => d.state === state);
  return found?.districts.map(d => d.district).sort() || [];
}

export function getCourtsForDistrict(state, district) {
  const stateData = STATE_DISTRICT_DATA.find(d => d.state === state);
  const districtData = stateData?.districts.find(d => d.district === district);
  return districtData?.courts || [];
}

export function getPoliceStationsForDistrict(state, district) {
  const stateData = STATE_DISTRICT_DATA.find(d => d.state === state);
  const districtData = stateData?.districts.find(d => d.district === district);
  return districtData?.policeStations || [];
}