/* ************************************************************************** */
/*                                                                            */
/*                                                        :::      ::::::::   */
/*   time_log.c                                         :+:      :+:    :+:   */
/*                                                    +:+ +:+         +:+     */
/*   By: yuhli <yuhli@student.42madrid.com>         +#+  +:+       +#+        */
/*                                                +#+#+#+#+#+   +#+           */
/*   Created: 2026/06/22 01:09:07 by yuhli             #+#    #+#             */
/*   Updated: 2026/06/22 01:09:07 by yuhli            ###   ########.fr       */
/*                                                                            */
/* ************************************************************************** */

#include "codexion.h"

long	now_ms(void)
{
	struct timeval	tv;

	gettimeofday(&tv, NULL);
	return (tv.tv_sec * 1000L + tv.tv_usec / 1000L);
}

long	elapsed_ms(t_sim *sim)
{
	return (now_ms() - sim->begin_time);
}

void	log_state(t_sim *sim, int id, const char *msg)
{
	int	stopped;

	pthread_mutex_lock(&sim->mutex);
	stopped = sim->stop;
	pthread_mutex_unlock(&sim->mutex);
	pthread_mutex_lock(&sim->log_mutex);
	if (!stopped || strcmp(msg, "burned out") == 0)
		printf("%ld %d %s\n", elapsed_ms(sim), id, msg);
	pthread_mutex_unlock(&sim->log_mutex);
}

void	ms_sleep(t_sim *sim, long duration)
{
	long	end;

	end = now_ms() + duration;
	while (now_ms() < end)
	{
		pthread_mutex_lock(&sim->mutex);
		if (sim->stop)
		{
			pthread_mutex_unlock(&sim->mutex);
			return ;
		}
		pthread_mutex_unlock(&sim->mutex);
		usleep(500);
	}
}
