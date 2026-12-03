import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
from time import perf_counter
from core import load_places, Problem, Limits
from algorithms import genetic, ant_colony

st.set_page_config(page_title='Туристические маршруты',layout='wide')
st.title('Оптимизация туристического маршрута')
st.caption('Иркутск · Генетический и муравьиный алгоритмы')
st.warning('Учебный прототип: цены, длительность и привлекательность условные. Расстояния оценены по координатам с коэффициентом 1,25; линии на схеме не являются пешеходными путями.')
places=load_places()
with st.sidebar:
    budget=st.number_input('Бюджет, ₽',0,20000,3000,100)
    hours=st.slider('Время, ч',1,12,8)
    km=st.slider('Расстояние, км',1,30,10)
    cats=st.multiselect('Категории',sorted({p.category for p in places}),default=['Музеи','Парки','Архитектура','Памятники'])
    mode=st.radio('Алгоритм',['Оба','Генетический','Муравьиный'])
    iterations=st.slider('Итерации',10,200,60,10)
    size=st.slider('Популяция / муравьи',10,80,30,10)
    mutation=st.slider('Вероятность мутации',0.0,1.0,0.25)
    evaporation=st.slider('Испарение феромона',0.05,0.95,0.3)
    seed=st.number_input('Seed',0,100000,42)
    run=st.button('Рассчитать маршрут',type='primary')
problem=Problem([p for p in places if p.category in cats],Limits(budget,hours*60,km))
with st.expander('Исходные данные'):
    st.dataframe(pd.DataFrame([vars(p) for p in problem.places.values()]),hide_index=True)
if run:
    results=[]
    with st.spinner('Расчёт маршрутов'):
        for name,solver,kwargs in [('ГА',genetic.solve,dict(population=size,mutation=mutation)),('ACO',ant_colony.solve,dict(ants=size,evaporation=evaporation))]:
            if mode!='Оба' and mode!=('Генетический' if name=='ГА' else 'Муравьиный'):continue
            start=perf_counter();r=solver(problem,iterations=iterations,seed=seed,**kwargs);results.append((name,r,perf_counter()-start))
    st.dataframe(pd.DataFrame([{'Алгоритм':n,'Объекты':len(r.route),'Балл':round(r.metrics.score,2),'Км':round(r.metrics.km,2),'Минуты':round(r.metrics.minutes,1),'₽':r.metrics.cost,'Расчёт, с':round(t,3)} for n,r,t in results]),hide_index=True)
    st.success('Лучший найденный: '+max(results,key=lambda x:x[1].metrics.score)[0])
    st.subheader('Сходимость: лучший балл')
    st.line_chart(pd.DataFrame({n:r.history for n,r,t in results},index=range(1,iterations+1)))
    st.subheader('Динамика среднего балла')
    st.line_chart(pd.DataFrame({n:r.mean_history for n,r,t in results},index=range(1,iterations+1)))
    for tab,(name,r,t) in zip(st.tabs([n for n,_,_ in results]),results):
        with tab:
            st.write('Начало и конец: сквер Кирова')
            coords=[problem.start]+[(problem.places[i].lat,problem.places[i].lon) for i in r.route]+[problem.start]
            fig,ax=plt.subplots(figsize=(8,5));ax.plot([x[1] for x in coords],[x[0] for x in coords],'-o')
            for i,(lat,lon) in enumerate(coords[:-1]):ax.annotate(str(i),(lon,lat),xytext=(4,4),textcoords='offset points')
            ax.set_xlabel('Долгота');ax.set_ylabel('Широта');ax.grid(alpha=.3);st.pyplot(fig);plt.close(fig)
            table=pd.DataFrame([{'№':k,'Объект':problem.places[i].name,'Категория':problem.places[i].category,'₽':problem.places[i].cost,'Минуты посещения':problem.places[i].minutes} for k,i in enumerate(r.route,1)])
            st.dataframe(table,hide_index=True);st.download_button('Скачать маршрут CSV',table.to_csv(index=False).encode('utf-8-sig'),f'route_{name}.csv',key=name)
