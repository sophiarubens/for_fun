
import numpy as np
from matplotlib import pyplot as plt
from matplotlib.ticker import MaxNLocator
import requests
import cartopy.crs as ccrs
import cartopy
from adjustText import adjust_text

class flight_data(object):
    def __init__(self,file_name):
        origin,destin,airline,month,year,distkm=np.genfromtxt(file_name,delimiter=",",
                                                              usecols=(0,1,2,3,4,5),dtype=[("origin", "U10"),
                                                                                           ("destin", "U10"),
                                                                                           ("airline", "U20"),
                                                                                           ("month", "U10"),
                                                                                           ("year", "i4"),
                                                                                           ("distkm", "f8")],
                                                              skip_header=1,unpack=True,autostrip=True)

        self.origin=origin
        self.destin=destin
        self.airline=airline
        self.month=month
        self.year=year
        self.distkm=distkm

        routes=[]
        for i,orig in enumerate(origin):
            routes.append(orig+"-"+destin[i])
        self.routes_raw=routes # two directions still separate
        N_flights=len(origin)
        self.N_flights=N_flights
        route_indices=np.ones(N_flights,dtype=bool)
        for i in range(N_flights):
            for j in range(i,N_flights):
                routes_j=routes[j]
                if routes[i][:3]==routes_j[-3:]:
                    routes[j]=routes_j[-3:]+"-"+routes_j[:3]
        routes_reordered=routes # keep one direction
        for i,route_i in enumerate(routes_reordered):
            a=route_i[:3]
            b=route_i[-3:]
            if a>b:
                routes_reordered[i]=b+"-"+a
        self.routes_reordered=routes_reordered

        airports=np.concatenate([origin,destin])
        self.airports=airports
        unique_airports=np.unique(airports)
        self.unique_airports=np.append(unique_airports,"buffer")

        unique_airlines=np.unique(airline)
        self.unique_airlines=np.append(unique_airlines,"zzzbuffer")
        unique_origins=np.unique(origin)
        self.unique_origins=np.append(unique_origins,"zzzbuffer")
        unique_destins=np.unique(destin)
        self.unique_destins=np.append(unique_destins,"zzzbuffer")

        unique_routes=np.unique(routes_reordered)
        for i,route_i in enumerate(unique_routes):
            a=route_i[:3]
            b=route_i[-3:]
            if a>b:
                unique_routes[i]=b+"-"+a
        unique_routes=np.append(unique_routes,"zzzbuffer")
        self.unique_routes=unique_routes
        year_lo=np.min(year)
        year_hi=np.max(year)
        self.unique_years=np.arange(year_lo,year_hi+2)

    def per_airport(self):
        flights_per_airport_histogram,_=np.histogram(self.airports,bins=self.unique_airports)
        sort_array=np.flip(np.argsort(flights_per_airport_histogram))
        plt.figure(figsize=(16,2))
        plt.bar(self.unique_airports[:-1][sort_array],flights_per_airport_histogram[sort_array])
        plt.xticks(rotation=45)
        plt.title("visits per airport")
        plt.savefig("airport_histogram.png")

    def per_year(self):
        flights_per_year_histogram,_=np.histogram(self.year,bins=self.unique_years)
        plt.figure(figsize=(6,3))
        plt.bar(self.unique_years[:-1],flights_per_year_histogram)
        plt.title("flights per year")
        plt.savefig("flights_per_year_histogram.png")

        km_per_year_histogram,_=np.histogram(self.year,weights=self.distkm,bins=self.unique_years)
        plt.figure(figsize=(6,3))
        plt.bar(self.unique_years[:-1],km_per_year_histogram)
        plt.title("km per year")
        plt.savefig("km_per_year_histogram.png")

    def per_airline(self):
        flights_per_airline_histogram,_=np.histogram(self.airline,bins=self.unique_airlines)
        sort_array=np.flip(np.argsort(flights_per_airline_histogram))
        plt.figure(figsize=(20,3))
        plt.bar(self.unique_airlines[:-1][sort_array],flights_per_airline_histogram[sort_array])
        plt.xticks(rotation=80)
        plt.title("flights per airline")
        plt.savefig("flights_per_airline_histogram.png")

        km_per_airline_histogram,_=np.histogram(self.airline,weights=self.distkm,bins=self.unique_airlines)
        sort_array=np.flip(np.argsort(km_per_airline_histogram))
        plt.figure(figsize=(20,3))
        plt.bar(self.unique_airlines[:-1][sort_array],km_per_airline_histogram[sort_array])
        plt.xticks(rotation=80)
        plt.title("km per airline")
        plt.savefig("km_per_airline_histogram.png")

        ratio=km_per_airline_histogram/flights_per_airline_histogram
        sort_array=np.flip(np.argsort(ratio))
        plt.figure(figsize=(20,3))
        plt.bar(self.unique_airlines[:-1][sort_array],ratio[sort_array])
        plt.xticks(rotation=80)
        plt.title("average km per flight, by airline")
        plt.savefig("average_km_per_flight_by_airline.png")

    def per_route(self):
        flights_per_route_histogram,_=np.histogram(self.routes_reordered,bins=self.unique_routes)
        sort_array=np.flip(np.argsort(flights_per_route_histogram))
        plt.figure(figsize=(20,3))
        plt.bar(self.unique_routes[:-1][sort_array],flights_per_route_histogram[sort_array])
        plt.xticks(rotation=80)
        ax=plt.gca()
        ax.yaxis.set_major_locator(MaxNLocator(integer=True))
        plt.title("flights per route (or its reverse)")
        plt.savefig("flights_per_route_histogram.png")

        km_per_route_histogram,_=np.histogram(self.routes_reordered,weights=self.distkm,bins=self.unique_routes)
        sort_array=np.flip(np.argsort(km_per_route_histogram))
        plt.figure(figsize=(20,3))
        plt.bar(self.unique_routes[:-1][sort_array],km_per_route_histogram[sort_array])
        plt.xticks(rotation=80)
        plt.title("km per route (or its reverse)")
        plt.savefig("km_per_route_histogram.png")

    def maps(self,airport_coordinates_source=None):
        if airport_coordinates_source is None:
            airport_coordinates_source="https://raw.githubusercontent.com/mwgg/Airports/refs/heads/master/airports.json"

        f = requests.get(airport_coordinates_source)
        data = f.json()
        iata = np.asarray([entry["iata"] for entry in data.values()])
        lat =  np.asarray([entry["lat"] for entry in data.values()])
        lon =  np.asarray([entry["lon"] for entry in data.values()])

        origin_lons=np.zeros(self.N_flights)
        origin_lats=np.zeros(self.N_flights)
        destin_lons=np.zeros(self.N_flights)
        destin_lats=np.zeros(self.N_flights)

        fig=plt.figure(figsize=(10,5))
        # ax=fig.add_subplot(1,1,1,projection=ccrs.Mollweide())
        texts_origins=[]
        texts_destins=[]

        ax=plt.axes(projection=ccrs.Mollweide())
        crs=ccrs.Geodetic()
        transform=crs._as_mpl_transform(ax)
        ax.add_feature(cartopy.feature.OCEAN)
        ax.add_feature(cartopy.feature.LAND)
        ax.add_feature(cartopy.feature.BORDERS, linestyle=':', edgecolor='gray')
        ax.coastlines()

        airports_so_far=[]
        for i,origin in enumerate(self.origin):
            destin=self.destin[i]
            arg_of_origin=np.argwhere(iata==origin)[0][0]
            arg_of_destin=np.argwhere(iata==destin)[0][0]

            origin_lons_i=lon[arg_of_origin]
            origin_lats_i=lat[arg_of_origin]
            destin_lons_i=lon[arg_of_destin]
            destin_lats_i=lat[arg_of_destin]

            ax.plot([origin_lons_i,destin_lons_i],
                    [origin_lats_i,destin_lats_i],
                    c="tab:purple",lw=1,marker=".",
                    transform=ccrs.Geodetic()) # ccrs.PlateCarree()

            origin_lons[i]=origin_lons_i
            origin_lats[i]=origin_lats_i
            destin_lons[i]=destin_lons_i
            destin_lats[i]=destin_lats_i

            iata_origin_i=iata[arg_of_origin]
            iata_destin_i=iata[arg_of_destin]

            if not np.any(iata_origin_i==airports_so_far):
                texts_origins.append(ax.annotate(iata[arg_of_origin],xy=(origin_lons_i,origin_lats_i),xycoords=transform)) # ,textcoords="offset points"
            if not np.any(iata_destin_i==airports_so_far):
                texts_destins.append(ax.annotate(iata[arg_of_destin],xy=(destin_lons_i,destin_lats_i),xycoords=transform))
            airports_so_far=np.asarray(np.append(airports_so_far,[iata_origin_i,iata_destin_i]))

        adjust_text(texts_origins,add_objects=[ax.scatter(origin_lats,origin_lons)])
        adjust_text(texts_destins,add_objects=[ax.scatter(destin_lats,destin_lons)])
        plt.savefig("routes_map.png")

flights=flight_data("flight_history_raw.csv")
flights.maps()
flights.per_airport()
flights.per_year()
flights.per_airline()
flights.per_route()